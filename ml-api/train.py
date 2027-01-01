from src.pipeline.train_pipeline import run_training_pipeline

if __name__ == "__main__":
    summary = run_training_pipeline()
    print("\nTraining Summary:")
    print(f"  Best Model : {summary['best_model']} (F1 = {summary['best_f1_score']})")
    for key, scores in summary["models"].items():
        print(f"  - {key.upper():<4}: Accuracy={scores['accuracy']}, F1={scores['f1_score']}, AUC={scores['roc_auc']}")
