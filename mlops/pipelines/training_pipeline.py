"""AI Model Training Pipeline with MLflow tracking"""
import mlflow, mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
import pandas as pd, json, logging, argparse, os
from datetime import datetime

logger = logging.getLogger(__name__)

class ModelTrainingPipeline:
    def __init__(self, config: dict):
        self.config = config
        self.client = MlflowClient(tracking_uri=config["mlflow_uri"])
        mlflow.set_tracking_uri(config["mlflow_uri"])

    def run(self):
        mlflow.set_experiment(self.config.get("experiment", "default"))
        with mlflow.start_run(run_name=f"train-{datetime.now().isoformat()}") as run:
            mlflow.log_params(self.config)
            mlflow.set_tags({"triggered_by": self.config.get("trigger","manual"),
                             "git_sha": os.getenv("GIT_SHA","unknown")})
            X_train, X_val, y_train, y_val = self._load_data()
            model = self._train_model(X_train, y_train)
            metrics = self._evaluate(model, X_val, y_val)
            mlflow.log_metrics(metrics)
            logger.info(f"Metrics: {metrics}")
            if metrics["f1_score"] >= self.config.get("min_f1_threshold", 0.85):
                mlflow.sklearn.log_model(model, "model",
                    registered_model_name=self.config["model_name"])
                self._maybe_promote(metrics)
            else:
                logger.warning("Model below quality threshold")
            return run.info.run_id

    def _load_data(self):
        # Simulate: load from S3/feature store
        import numpy as np
        from sklearn.model_selection import train_test_split
        X = np.random.randn(1000, 20)
        y = (X[:, 0] + X[:, 1] > 0).astype(int)
        return train_test_split(X, y, test_size=0.2, random_state=42)

    def _train_model(self, X, y):
        pipe = Pipeline([("scaler", StandardScaler()),
                         ("clf", GradientBoostingClassifier(
                             n_estimators=self.config.get("n_estimators",100),
                             learning_rate=self.config.get("learning_rate",0.1),
                             max_depth=self.config.get("max_depth",6), random_state=42))])
        return pipe.fit(X, y)

    def _evaluate(self, model, X, y):
        yp = model.predict(X)
        yprob = model.predict_proba(X)[:,1]
        return {"f1_score": f1_score(y,yp,average="weighted"),
                "precision": precision_score(y,yp,average="weighted"),
                "recall": recall_score(y,yp,average="weighted"),
                "roc_auc": roc_auc_score(y,yprob)}

    def _maybe_promote(self, metrics):
        try:
            vs = self.client.get_latest_versions(self.config["model_name"], stages=["Staging"])
            if vs:
                prev = self.client.get_run(vs[0].run_id).data.metrics
                if metrics["f1_score"] > prev.get("f1_score", 0):
                    logger.info("New model outperforms staging — promoting")
        except Exception as e:
            logger.error(f"Promotion check failed: {e}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--config", default="services/model-training/config/training_config.json")
    p.add_argument("--trigger", default="manual")
    args = p.parse_args()
    with open(args.config) as f:
        cfg = json.load(f)
    cfg["trigger"] = args.trigger
    run_id = ModelTrainingPipeline(cfg).run()
    print(f"Done. Run ID: {run_id}")
