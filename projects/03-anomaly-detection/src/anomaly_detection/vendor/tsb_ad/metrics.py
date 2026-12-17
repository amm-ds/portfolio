from .basic_metrics import basic_metricor, generate_curve


def get_metrics(score, labels, slidingWindow=100, pred=None, version='opt', thre=250):
    """Threshold-independent TSB-AD metrics (AUC-ROC, AUC-PR, VUS-ROC, VUS-PR)."""
    _ = pred
    metrics = {}
    grader = basic_metricor()
    metrics['AUC-ROC'] = grader.metric_ROC(labels, score)
    metrics['AUC-PR'] = grader.metric_PR(labels, score)
    _, _, _, _, _, _, VUS_ROC, VUS_PR = generate_curve(
        labels.astype(int), score, slidingWindow, version, thre
    )
    metrics['VUS-PR'] = VUS_PR
    metrics['VUS-ROC'] = VUS_ROC
    return metrics
