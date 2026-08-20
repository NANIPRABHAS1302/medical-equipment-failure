#!/usr/bin/env python3
"""
Complete ML Model Evaluation Audit for KALMAN
Evaluates Logistic Regression and Random Forest on held-out test set
"""

import json
import logging
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
    auc, confusion_matrix, classification_report, roc_curve, precision_recall_curve
)
import joblib
import warnings
warnings.filterwarnings('ignore')

from src import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

np.random.seed(config.RANDOM_STATE)
plt.style.use('dark_background')
sns.set_palette("husl")

class MLEvaluationAudit:
    def __init__(self):
        self.results = {}
        self.output_dir = Path("outputs/evaluation")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def prepare_features(self, df):
        """Prepare features for ML: encode categorical, handle missing."""
        X = df[config.BASE_FEATURES].copy()

        le_dict = {}
        for col in config.CATEGORICAL_FEATURES:
            if col in X.columns:
                le = LabelEncoder()
                X[col] = le.fit_transform(X[col].astype(str))
                le_dict[col] = le

        X = X.fillna(X.mean(numeric_only=True))
        return X, le_dict

    def audit_dataset(self, df):
        """1. Dataset Audit"""
        logger.info("\n" + "="*80)
        logger.info("1. DATASET AUDIT")
        logger.info("="*80)

        audit = {
            "total_rows": len(df),
            "positive_failure_flag": int((df['failure_flag'] == 1).sum()),
            "negative_failure_flag": int((df['failure_flag'] == 0).sum()),
            "positive_percentage": float((df['failure_flag'] == 1).sum() / len(df) * 100),
            "negative_percentage": float((df['failure_flag'] == 0).sum() / len(df) * 100),
            "missing_values": int(df.isnull().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "duplicate_device_ids": int(df['device_id'].duplicated().sum()),
            "columns": list(df.columns),
            "shape": list(df.shape)
        }

        logger.info(f"Total rows: {audit['total_rows']}")
        logger.info(f"Positive (failure_flag=1): {audit['positive_failure_flag']} ({audit['positive_percentage']:.2f}%)")
        logger.info(f"Negative (failure_flag=0): {audit['negative_failure_flag']} ({audit['negative_percentage']:.2f}%)")
        logger.info(f"Missing values: {audit['missing_values']}")
        logger.info(f"Duplicate rows: {audit['duplicate_rows']}")
        logger.info(f"Duplicate device IDs: {audit['duplicate_device_ids']}")

        with open(self.output_dir / "dataset_audit.json", "w") as f:
            json.dump(audit, f, indent=2)

        return audit

    def audit_features(self, df):
        """2. Feature Audit"""
        logger.info("\n" + "="*80)
        logger.info("2. FEATURE AUDIT")
        logger.info("="*80)

        X, _ = self.prepare_features(df)

        features = []
        for col in X.columns:
            features.append({
                "name": col,
                "dtype": str(X[col].dtype),
                "role": "model_feature"
            })

        # Mark failure_flag
        features.append({
            "name": "failure_flag",
            "dtype": str(df['failure_flag'].dtype),
            "role": "target (NOT feature)"
        })

        logger.info(f"Total features: {len(features)-1}")
        logger.info("Features used:")
        for f in features[:-1]:
            logger.info(f"  {f['name']}: {f['dtype']}")

        return features

    def audit_train_test_split(self, X, y):
        """3. Train/Test Audit"""
        logger.info("\n" + "="*80)
        logger.info("3. TRAIN/TEST AUDIT")
        logger.info("="*80)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=config.RANDOM_STATE, stratify=y
        )

        audit = {
            "train_rows": len(X_train),
            "test_rows": len(X_test),
            "train_positives": int((y_train == 1).sum()),
            "train_negatives": int((y_train == 0).sum()),
            "test_positives": int((y_test == 1).sum()),
            "test_negatives": int((y_test == 0).sum()),
            "split_ratio": "80/20",
            "stratified": True,
            "random_state": config.RANDOM_STATE,
            "train_positive_rate": float((y_train == 1).sum() / len(y_train)),
            "test_positive_rate": float((y_test == 1).sum() / len(y_test))
        }

        logger.info(f"Train: {audit['train_rows']} ({audit['train_positives']} positive)")
        logger.info(f"Test: {audit['test_rows']} ({audit['test_positives']} positive)")
        logger.info(f"Train positive rate: {audit['train_positive_rate']:.4f}")
        logger.info(f"Test positive rate: {audit['test_positive_rate']:.4f}")

        return X_train, X_test, y_train, y_test, audit

    def evaluate_model(self, y_test, y_pred, y_proba):
        """Calculate comprehensive metrics"""
        metrics = {
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "precision": float(precision_score(y_test, y_pred, zero_division=0)),
            "recall": float(recall_score(y_test, y_pred, zero_division=0)),
            "f1": float(f1_score(y_test, y_pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, y_proba)),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "false_negatives": int(confusion_matrix(y_test, y_pred)[1, 0]),
            "false_positives": int(confusion_matrix(y_test, y_pred)[0, 1]),
            "true_negatives": int(confusion_matrix(y_test, y_pred)[0, 0]),
            "true_positives": int(confusion_matrix(y_test, y_pred)[1, 1])
        }

        # Calculate PR-AUC
        precision_vals, recall_vals, _ = precision_recall_curve(y_test, y_proba)
        metrics["pr_auc"] = float(auc(recall_vals, precision_vals))

        return metrics

    def evaluate_logistic_regression(self, X_train, X_test, y_train, y_test):
        """4. Logistic Regression Evaluation"""
        logger.info("\n" + "="*80)
        logger.info("4. LOGISTIC REGRESSION EVALUATION")
        logger.info("="*80)

        # Load model
        lr_path = Path("models/logistic_regression/model.joblib")
        scaler_path = Path("models/logistic_regression/scaler.joblib")

        lr = joblib.load(lr_path)
        scaler = joblib.load(scaler_path)

        # Scale test data
        X_test_scaled = scaler.transform(X_test)

        y_pred = lr.predict(X_test_scaled)
        y_proba = lr.predict_proba(X_test_scaled)[:, 1]

        metrics = self.evaluate_model(y_test, y_pred, y_proba)

        logger.info(f"Accuracy: {metrics['accuracy']:.4f}")
        logger.info(f"Precision: {metrics['precision']:.4f}")
        logger.info(f"Recall: {metrics['recall']:.4f}")
        logger.info(f"F1: {metrics['f1']:.4f}")
        logger.info(f"ROC-AUC: {metrics['roc_auc']:.4f}")
        logger.info(f"PR-AUC: {metrics['pr_auc']:.4f}")
        logger.info(f"False Negatives: {metrics['false_negatives']}")

        with open(self.output_dir / "logistic_regression_metrics.json", "w") as f:
            json.dump(metrics, f, indent=2)

        # Save ROC curve data
        fpr, tpr, _ = roc_curve(y_test, y_proba)
        precision_vals, recall_vals, _ = precision_recall_curve(y_test, y_proba)

        return {
            "model": lr,
            "scaler": scaler,
            "metrics": metrics,
            "y_pred": y_pred,
            "y_proba": y_proba,
            "fpr": fpr,
            "tpr": tpr,
            "precision": precision_vals,
            "recall": recall_vals,
            "X_test_scaled": X_test_scaled
        }

    def evaluate_random_forest(self, X_test, y_test):
        """5. Random Forest Evaluation"""
        logger.info("\n" + "="*80)
        logger.info("5. RANDOM FOREST EVALUATION")
        logger.info("="*80)

        # Load model
        rf_path = Path("models/random_forest/model.joblib")
        rf = joblib.load(rf_path)

        y_pred = rf.predict(X_test)
        y_proba = rf.predict_proba(X_test)[:, 1]

        metrics = self.evaluate_model(y_test, y_pred, y_proba)

        logger.info(f"Accuracy: {metrics['accuracy']:.4f}")
        logger.info(f"Precision: {metrics['precision']:.4f}")
        logger.info(f"Recall: {metrics['recall']:.4f}")
        logger.info(f"F1: {metrics['f1']:.4f}")
        logger.info(f"ROC-AUC: {metrics['roc_auc']:.4f}")
        logger.info(f"PR-AUC: {metrics['pr_auc']:.4f}")
        logger.info(f"False Negatives: {metrics['false_negatives']}")

        with open(self.output_dir / "random_forest_metrics.json", "w") as f:
            json.dump(metrics, f, indent=2)

        # Save ROC curve data
        fpr, tpr, _ = roc_curve(y_test, y_proba)
        precision_vals, recall_vals, _ = precision_recall_curve(y_test, y_proba)

        return {
            "model": rf,
            "metrics": metrics,
            "y_pred": y_pred,
            "y_proba": y_proba,
            "fpr": fpr,
            "tpr": tpr,
            "precision": precision_vals,
            "recall": recall_vals
        }

    def compare_models(self, lr_results, rf_results):
        """6. Model Comparison"""
        logger.info("\n" + "="*80)
        logger.info("6. MODEL COMPARISON")
        logger.info("="*80)

        comparison = pd.DataFrame({
            "model": ["Logistic Regression", "Random Forest"],
            "accuracy": [lr_results["metrics"]["accuracy"], rf_results["metrics"]["accuracy"]],
            "precision": [lr_results["metrics"]["precision"], rf_results["metrics"]["precision"]],
            "recall": [lr_results["metrics"]["recall"], rf_results["metrics"]["recall"]],
            "f1": [lr_results["metrics"]["f1"], rf_results["metrics"]["f1"]],
            "roc_auc": [lr_results["metrics"]["roc_auc"], rf_results["metrics"]["roc_auc"]],
            "pr_auc": [lr_results["metrics"]["pr_auc"], rf_results["metrics"]["pr_auc"]]
        })

        comparison.to_csv(self.output_dir / "model_comparison.csv", index=False)

        logger.info("\nModel Comparison:")
        logger.info(comparison.to_string())

        best_roc = "Random Forest" if rf_results["metrics"]["roc_auc"] > lr_results["metrics"]["roc_auc"] else "Logistic Regression"
        best_pr = "Random Forest" if rf_results["metrics"]["pr_auc"] > lr_results["metrics"]["pr_auc"] else "Logistic Regression"
        best_f1 = "Random Forest" if rf_results["metrics"]["f1"] > lr_results["metrics"]["f1"] else "Logistic Regression"

        logger.info(f"\nBest ROC-AUC: {best_roc}")
        logger.info(f"Best PR-AUC: {best_pr}")
        logger.info(f"Best F1: {best_f1}")

        return comparison

    def analyze_safety_metrics(self, y_test, lr_results, rf_results):
        """7. Safety-Oriented Analysis"""
        logger.info("\n" + "="*80)
        logger.info("7. SAFETY-ORIENTED ANALYSIS")
        logger.info("="*80)

        lr_fn = lr_results["metrics"]["false_negatives"]
        lr_fp = lr_results["metrics"]["false_positives"]
        rf_fn = rf_results["metrics"]["false_negatives"]
        rf_fp = rf_results["metrics"]["false_positives"]

        total_positives = (y_test == 1).sum()

        logger.info(f"\nTotal failure-positive devices in test set: {total_positives}")
        logger.info(f"\nLogistic Regression:")
        logger.info(f"  False Negatives: {lr_fn} (missed {lr_fn/total_positives*100:.1f}% of failures)")
        logger.info(f"  False Positives: {lr_fp}")
        logger.info(f"\nRandom Forest:")
        logger.info(f"  False Negatives: {rf_fn} (missed {rf_fn/total_positives*100:.1f}% of failures)")
        logger.info(f"  False Positives: {rf_fp}")

        logger.info(f"\nINTERPRETATION:")
        logger.info(f"False negatives are critical in a safety context—missed failures could")
        logger.info(f"lead to unsafe equipment reaching users. The model with lower false")
        logger.info(f"negatives is preferable, even if it has higher false positives (false alarms).")

        return {"lr_fn": lr_fn, "rf_fn": rf_fn, "total_positives": total_positives}

    def generate_confusion_matrices(self, y_test, lr_results, rf_results):
        """8. Confusion Matrices"""
        logger.info("\n" + "="*80)
        logger.info("8. CONFUSION MATRICES")
        logger.info("="*80)

        fig, axes = plt.subplots(1, 2, figsize=(14, 5))

        # Logistic Regression
        cm_lr = confusion_matrix(y_test, lr_results["y_pred"])
        sns.heatmap(cm_lr, annot=True, fmt='d', cmap='RdYlGn_r', ax=axes[0], cbar=False)
        axes[0].set_title('Logistic Regression')
        axes[0].set_ylabel('Actual')
        axes[0].set_xlabel('Predicted')

        # Random Forest
        cm_rf = confusion_matrix(y_test, rf_results["y_pred"])
        sns.heatmap(cm_rf, annot=True, fmt='d', cmap='RdYlGn_r', ax=axes[1], cbar=False)
        axes[1].set_title('Random Forest')
        axes[1].set_ylabel('Actual')
        axes[1].set_xlabel('Predicted')

        plt.tight_layout()
        plt.savefig(self.output_dir / "confusion_matrices.png", dpi=150, bbox_inches='tight')
        plt.close()

        logger.info("Saved: confusion_matrices.png")

    def generate_roc_pr_curves(self, y_test, lr_results, rf_results):
        """9. ROC & PR Curves"""
        logger.info("\n" + "="*80)
        logger.info("9. ROC & PR CURVES")
        logger.info("="*80)

        fig, axes = plt.subplots(1, 2, figsize=(14, 5))

        # ROC Curves
        axes[0].plot([0, 1], [0, 1], 'k--', label='Random (AUC=0.50)', linewidth=2)
        axes[0].plot(lr_results["fpr"], lr_results["tpr"],
                    label=f'Logistic Regression (AUC={lr_results["metrics"]["roc_auc"]:.3f})', linewidth=2)
        axes[0].plot(rf_results["fpr"], rf_results["tpr"],
                    label=f'Random Forest (AUC={rf_results["metrics"]["roc_auc"]:.3f})', linewidth=2)
        axes[0].set_xlabel('False Positive Rate')
        axes[0].set_ylabel('True Positive Rate')
        axes[0].set_title('ROC Curve Comparison')
        axes[0].legend()
        axes[0].grid(alpha=0.3)

        # PR Curves
        axes[1].plot([0, 1], [.5, .5], 'k--', label='Baseline', linewidth=2)
        axes[1].plot(lr_results["recall"], lr_results["precision"],
                    label=f'Logistic Regression (AUC={lr_results["metrics"]["pr_auc"]:.3f})', linewidth=2)
        axes[1].plot(rf_results["recall"], rf_results["precision"],
                    label=f'Random Forest (AUC={rf_results["metrics"]["pr_auc"]:.3f})', linewidth=2)
        axes[1].set_xlabel('Recall')
        axes[1].set_ylabel('Precision')
        axes[1].set_title('Precision-Recall Curve Comparison')
        axes[1].legend()
        axes[1].grid(alpha=0.3)

        plt.tight_layout()
        plt.savefig(self.output_dir / "roc_pr_comparison.png", dpi=150, bbox_inches='tight')
        plt.close()

        logger.info("Saved: roc_pr_comparison.png")

    def feature_importance(self, X_test, lr_results, rf_results):
        """10. Feature Importance"""
        logger.info("\n" + "="*80)
        logger.info("10. FEATURE IMPORTANCE")
        logger.info("="*80)

        # Random Forest
        rf_imp = pd.DataFrame({
            "feature": X_test.columns,
            "importance": rf_results["model"].feature_importances_
        }).sort_values("importance", ascending=False)

        rf_imp.to_csv(self.output_dir / "random_forest_feature_importance.csv", index=False)
        logger.info("Random Forest top 10 features:")
        logger.info(rf_imp.head(10).to_string())

        # Logistic Regression coefficients
        lr_coef = pd.DataFrame({
            "feature": X_test.columns,
            "coefficient": np.abs(lr_results["model"].coef_[0])
        }).sort_values("coefficient", ascending=False)

        lr_coef.to_csv(self.output_dir / "logistic_regression_coefficients.csv", index=False)
        logger.info("\nLogistic Regression top 10 features (by abs coefficient):")
        logger.info(lr_coef.head(10).to_string())

        # Visualization
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))

        rf_imp.head(10).plot(x='feature', y='importance', kind='barh', ax=axes[0])
        axes[0].set_title('Random Forest Feature Importance')
        axes[0].set_xlabel('Importance')

        lr_coef.head(10).plot(x='feature', y='coefficient', kind='barh', ax=axes[1])
        axes[1].set_title('Logistic Regression Coefficient Magnitude')
        axes[1].set_xlabel('Abs Coefficient')

        plt.tight_layout()
        plt.savefig(self.output_dir / "feature_importance.png", dpi=150, bbox_inches='tight')
        plt.close()

        return rf_imp, lr_coef

    def target_relationships(self, df):
        """11. Target Relationship Audit"""
        logger.info("\n" + "="*80)
        logger.info("11. TARGET RELATIONSHIP AUDIT")
        logger.info("="*80)

        telemetry_cols = ['usage_hours', 'temperature', 'vibration', 'error_code_count', 'recall_history_count']

        relationship = pd.DataFrame()
        for col in telemetry_cols:
            if col in df.columns:
                f0_mean = df[df['failure_flag'] == 0][col].mean()
                f1_mean = df[df['failure_flag'] == 1][col].mean()
                relationship.loc[col, 'failure=0_mean'] = f0_mean
                relationship.loc[col, 'failure=1_mean'] = f1_mean
                relationship.loc[col, 'difference'] = f1_mean - f0_mean

        logger.info("\nTarget Relationships:")
        logger.info(relationship.to_string())

        return relationship

    def cross_validation(self, X, y):
        """14. Cross Validation"""
        logger.info("\n" + "="*80)
        logger.info("14. CROSS VALIDATION")
        logger.info("="*80)

        skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=config.RANDOM_STATE)

        # Load models
        lr = joblib.load(Path("models/logistic_regression/model.joblib"))
        scaler = joblib.load(Path("models/logistic_regression/scaler.joblib"))
        rf = joblib.load(Path("models/random_forest/model.joblib"))

        cv_results = {}

        logger.info("\nLogistic Regression:")
        for fold, (train_idx, test_idx) in enumerate(skf.split(X, y), 1):
            X_train_cv, X_test_cv = X.iloc[train_idx], X.iloc[test_idx]
            y_train_cv, y_test_cv = y.iloc[train_idx], y.iloc[test_idx]

            X_train_scaled = scaler.fit_transform(X_train_cv)
            X_test_scaled = scaler.transform(X_test_cv)

            y_proba = lr.predict_proba(X_test_scaled)[:, 1]
            fold_roc = roc_auc_score(y_test_cv, y_proba)
            fold_f1 = f1_score(y_test_cv, lr.predict(X_test_scaled))

            logger.info(f"  Fold {fold}: ROC-AUC={fold_roc:.4f}, F1={fold_f1:.4f}")

        logger.info("\nRandom Forest:")
        for fold, (train_idx, test_idx) in enumerate(skf.split(X, y), 1):
            X_train_cv, X_test_cv = X.iloc[train_idx], X.iloc[test_idx]
            y_train_cv, y_test_cv = y.iloc[train_idx], y.iloc[test_idx]

            y_proba = rf.predict_proba(X_test_cv)[:, 1]
            fold_roc = roc_auc_score(y_test_cv, y_proba)
            fold_f1 = f1_score(y_test_cv, rf.predict(X_test_cv))

            logger.info(f"  Fold {fold}: ROC-AUC={fold_roc:.4f}, F1={fold_f1:.4f}")

    def baseline_comparison(self, y_train, y_test):
        """13. Baseline Comparison"""
        logger.info("\n" + "="*80)
        logger.info("13. BASELINE COMPARISON")
        logger.info("="*80)

        # Majority class baseline
        majority_class = (y_train == 1).sum() > (y_train == 0).sum()
        majority_pred = np.full_like(y_test, majority_class, dtype=int)

        baseline_acc = accuracy_score(y_test, majority_pred)
        logger.info(f"Majority class baseline accuracy: {baseline_acc:.4f}")

        return baseline_acc

    def run(self):
        """Execute complete audit"""
        logger.info("="*80)
        logger.info("KALMAN ML EVALUATION AUDIT")
        logger.info("="*80)

        # Load data
        df = pd.read_csv(config.DATA_PROCESSED_DIR / "medical_device_training.csv")

        # Run audits
        dataset_audit = self.audit_dataset(df)
        features = self.audit_features(df)

        X, _ = self.prepare_features(df)
        y = df['failure_flag']
        X_train, X_test, y_train, y_test, split_audit = self.audit_train_test_split(X, y)

        lr_results = self.evaluate_logistic_regression(X_train, X_test, y_train, y_test)
        rf_results = self.evaluate_random_forest(X_test, y_test)

        comparison = self.compare_models(lr_results, rf_results)
        safety = self.analyze_safety_metrics(y_test, lr_results, rf_results)

        self.generate_confusion_matrices(y_test, lr_results, rf_results)
        self.generate_roc_pr_curves(y_test, lr_results, rf_results)

        rf_imp, lr_coef = self.feature_importance(X_test, lr_results, rf_results)
        relationship = self.target_relationships(df)

        baseline_acc = self.baseline_comparison(y_train, y_test)
        self.cross_validation(X, y)

        logger.info("\n" + "="*80)
        logger.info("AUDIT COMPLETE")
        logger.info("="*80)
        logger.info("Outputs saved to outputs/evaluation/")

if __name__ == "__main__":
    audit = MLEvaluationAudit()
    audit.run()
