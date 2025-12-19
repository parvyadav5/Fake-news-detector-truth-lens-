# How to Retrain the Fake News Model

Yes! You can easily retrain the model with new datasets even after deployment.

## 1. Adding New Data
You have two options to add data:

### Option A: Custom CSV (Easiest)
1. Prepare your CSV file with `text` and `label` columns.
   - `label` can be `0`/`1` or `Fake`/`Real`.
2. Drop the file into the `data/custom/` folder.
   - The system will automatically pick up ANY CSV file in this folder.

### Option B: User Feedback
- The app automatically collects feedback in `data/feedback/user_feedback.jsonl`.
- This feedback is **automatically** included every time you retrain!

## 2. Retraining Process
Run these two commands in your terminal:

```bash
# 1. Merge all datasets (Original + LIAR + FakeNewsNet + Custom + Feedback)
python ml/merge_datasets.py

# 2. Train the model (Uses the new merged_dataset.csv)
python ml/trainer.py
```

## 3. Deployment
If you are deploying to a cloud server (like Render, Heroku, AWS):

1. **Retrain Locally**: Run the steps above on your machine.
2. **Commit Changes**: The training script updates `ml/models/classifier.pkl` and `ml/models/vectorizer.pkl`.
3. **Push to Git**:
   ```bash
   git add ml/models/
   git commit -m "Retrained model with new data"
   git push
   ```
4. **Redeploy**: Your cloud provider will pull the new model files and restart automatically.

## Summary
- **Frequency**: Retrain whenever you have significant new data (e.g., once a week).
- **History**: The `merged_dataset.csv` keeps growing, so you never lose old data.
