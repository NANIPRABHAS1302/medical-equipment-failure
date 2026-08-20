"""
Integration Test: Verify ML model changes don't break downstream systems
"""

import sys
import json
sys.path.insert(0, '.')

from backend.services.data_service import DataService
import pandas as pd

print("=" * 80)
print("KALMAN SYSTEM INTEGRATION TEST")
print("=" * 80)

# TEST 1: Backend data loading
print("\n1. Backend Data Loading")
print("-" * 80)
try:
    df = DataService.get_devices_dataframe()
    assert len(df) > 0, "No devices loaded"
    assert 'risk_score' in df.columns, "risk_score column missing"
    assert 'priority' in df.columns, "priority column missing"
    assert df['risk_score'].min() >= 0 and df['risk_score'].max() <= 1, "Invalid risk_score range"
    print(f"✅ Loaded {len(df):,} devices")
    print(f"✅ Columns present: {list(df.columns[:5])}...")
except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 2: Sample device retrieval
print("\n2. Sample Device Retrieval")
print("-" * 80)
try:
    sample = DataService.get_device_by_id(12530)
    assert sample is not None, "Device 12530 not found"
    assert sample['risk_score'] > 0, "Invalid risk_score"
    assert sample['priority'] in ['LOW', 'MEDIUM', 'HIGH'], "Invalid priority"
    print(f"✅ Device 12530 retrieved")
    print(f"   risk_score: {sample['risk_score']:.4f}")
    print(f"   priority: {sample['priority']}")
    print(f"   failure_flag: {sample['failure_flag']}")
except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 3: Summary statistics
print("\n3. Fleet Summary")
print("-" * 80)
try:
    summary = DataService.get_summary()
    assert summary['total_devices'] > 0, "No devices in summary"
    assert summary['high_risk_devices'] > 0, "No high-risk devices"
    assert summary['average_risk'] >= 0 and summary['average_risk'] <= 1, "Invalid average risk"
    print(f"✅ Summary loaded")
    print(f"   Total devices: {summary['total_devices']:,}")
    print(f"   High-risk: {summary['high_risk_devices']:,}")
    print(f"   Medium-risk: {summary['medium_risk_devices']:,}")
    print(f"   Low-risk: {summary['low_risk_devices']:,}")
    print(f"   Average risk: {summary['average_risk']:.4f}")
    print(f"   Active alerts: {summary['active_alerts']:,}")
except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 4: Predictions file integrity
print("\n4. Predictions File Integrity")
print("-" * 80)
try:
    predictions = pd.read_csv("outputs/predictions/predictions.csv")
    assert len(predictions) > 0, "No predictions"
    assert 'device_id' in predictions.columns, "device_id missing"
    assert 'risk_score' in predictions.columns, "risk_score missing"
    assert 'priority' in predictions.columns, "priority missing"
    assert predictions['risk_score'].min() >= 0 and predictions['risk_score'].max() <= 1, "Invalid risk_score"
    assert predictions['priority'].isin(['LOW', 'MEDIUM', 'HIGH']).all(), "Invalid priority values"
    print(f"✅ Predictions file valid")
    print(f"   Records: {len(predictions):,}")
    print(f"   Risk range: [{predictions['risk_score'].min():.3f}, {predictions['risk_score'].max():.3f}]")
    print(f"   Priorities: {dict(predictions['priority'].value_counts())}")
except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 5: Alerts file
print("\n5. Alerts File")
print("-" * 80)
try:
    alerts = DataService.get_alerts()
    assert len(alerts) > 0, "No alerts generated"
    assert 'device_id' in alerts.columns, "device_id missing"
    assert 'risk_score' in alerts.columns, "risk_score missing"
    print(f"✅ Alerts valid")
    print(f"   Total: {len(alerts):,}")
except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 6: Tickets file
print("\n6. Tickets File")
print("-" * 80)
try:
    tickets = DataService.get_tickets()
    assert len(tickets) > 0, "No tickets generated"
    assert 'ticket_id' in tickets.columns, "ticket_id missing"
    assert 'device_id' in tickets.columns, "device_id missing"
    assert 'status' in tickets.columns, "status missing"
    assert (tickets['requires_human_approval'] == True).all(), "Not all tickets require approval"
    assert (tickets['status'] == 'pending_human_approval').all(), "Not all tickets pending"
    print(f"✅ Tickets valid")
    print(f"   Total: {len(tickets):,}")
    print(f"   All require human approval: ✅")
    print(f"   All pending: ✅")
except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 7: Model files
print("\n7. Model Files")
print("-" * 80)
try:
    from pathlib import Path
    import joblib

    lr_model_path = Path("models/logistic_regression/model.joblib")
    lr_scaler_path = Path("models/logistic_regression/scaler.joblib")

    assert lr_model_path.exists(), "LR model not found"
    assert lr_scaler_path.exists(), "LR scaler not found"

    lr_model = joblib.load(lr_model_path)
    lr_scaler = joblib.load(lr_scaler_path)

    assert lr_model is not None, "LR model failed to load"
    assert lr_scaler is not None, "LR scaler failed to load"

    print(f"✅ Logistic Regression model loaded")
    print(f"   Model: {type(lr_model).__name__}")
    print(f"   Scaler: {type(lr_scaler).__name__}")

    # Test prediction
    import numpy as np
    X_test = np.random.randn(1, 7)
    X_test_scaled = lr_scaler.transform(X_test)
    pred = lr_model.predict_proba(X_test_scaled)
    assert pred.shape == (1, 2), "Invalid prediction shape"
    assert pred[0, 1] >= 0 and pred[0, 1] <= 1, "Invalid probability"
    print(f"   Test prediction: {pred[0, 1]:.4f} ✅")

except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 8: Model metadata
print("\n8. Model Metadata")
print("-" * 80)
try:
    metadata_path = Path("models/model_metadata.json")
    assert metadata_path.exists(), "Metadata not found"

    with open(metadata_path) as f:
        metadata = json.load(f)

    assert metadata['best_model'] == 'logistic_regression', "Wrong best model"
    print(f"✅ Model metadata valid")
    print(f"   Best model: {metadata['best_model']}")
    print(f"   Training date: {metadata['training_date']}")

except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 9: Data consistency
print("\n9. Data Consistency")
print("-" * 80)
try:
    # Check that all devices in predictions exist in main dataframe
    pred_ids = set(predictions['device_id'])
    main_ids = set(df['device_id'])
    missing = pred_ids - main_ids
    assert len(missing) == 0, f"Missing devices: {missing}"

    # Check that all alerts exist in main dataframe
    alert_ids = set(alerts['device_id']) if len(alerts) > 0 else set()
    missing = alert_ids - main_ids
    assert len(missing) == 0, f"Missing alert devices: {missing}"

    # Check that all tickets exist in main dataframe
    ticket_ids = set(tickets['device_id']) if len(tickets) > 0 else set()
    missing = ticket_ids - main_ids
    assert len(missing) == 0, f"Missing ticket devices: {missing}"

    print(f"✅ All data is consistent")
    print(f"   Devices in predictions: {len(pred_ids):,}")
    print(f"   Devices with alerts: {len(alert_ids):,}")
    print(f"   Devices with tickets: {len(ticket_ids):,}")

except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

# TEST 10: Priority threshold validation
print("\n10. Priority Threshold Validation")
print("-" * 80)
try:
    from src import config

    high_threshold = config.PRIORITY_THRESHOLDS['high_threshold']
    medium_threshold = config.PRIORITY_THRESHOLDS['medium_threshold']

    # Check thresholds are applied correctly
    high_pred = predictions[predictions['priority'] == 'HIGH']
    medium_pred = predictions[predictions['priority'] == 'MEDIUM']
    low_pred = predictions[predictions['priority'] == 'LOW']

    assert (high_pred['risk_score'] >= high_threshold).all(), "HIGH priority threshold violated"
    assert (medium_pred['risk_score'] >= medium_threshold).all() and \
           (medium_pred['risk_score'] < high_threshold).all(), "MEDIUM priority threshold violated"
    assert (low_pred['risk_score'] < medium_threshold).all(), "LOW priority threshold violated"

    print(f"✅ Priority thresholds correct")
    print(f"   HIGH: >= {high_threshold}")
    print(f"   MEDIUM: >= {medium_threshold} and < {high_threshold}")
    print(f"   LOW: < {medium_threshold}")

except Exception as e:
    print(f"❌ FAILED: {e}")
    sys.exit(1)

print("\n" + "=" * 80)
print("ALL INTEGRATION TESTS PASSED ✅")
print("=" * 80)
print("\nSummary:")
print(f"  • Backend data loading: ✅")
print(f"  • Device retrieval: ✅")
print(f"  • Summary statistics: ✅")
print(f"  • Predictions integrity: ✅")
print(f"  • Alerts generation: ✅")
print(f"  • Tickets generation: ✅")
print(f"  • Model files: ✅")
print(f"  • Model metadata: ✅")
print(f"  • Data consistency: ✅")
print(f"  • Priority thresholds: ✅")
print("\nSystem is ready for production deployment.")
print("=" * 80)
