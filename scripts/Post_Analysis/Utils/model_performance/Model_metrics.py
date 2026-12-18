"""Utilities for evaluating model simulations against observations."""

from __future__ import annotations

from typing import Dict

import numpy as np
from numpy.typing import ArrayLike


_MIN_POINTS_FOR_FULL_METRICS = 6
_METRIC_NAMES = ("NSE", "RMSE", "Corr", "KGE", "NMAE1R", "Bias", "PBIAS")


def calculate_metrics(y_true: ArrayLike, y_pred: ArrayLike) -> Dict[str, float]:
    """Calculate model performance metrics after removing non-finite pairs.

    Parameters
    ----------
    y_true
        Observed values.
    y_pred
        Simulated or predicted values.

    Returns
    -------
    dict
        Dictionary containing NSE, RMSE, Spearman correlation, KGE, NMAE1R,
        Bias and PBIAS. Bias and PBIAS use ``prediction - observation``, so
        positive values indicate model overestimation.
    """

    observations, predictions = _valid_pairs(y_true, y_pred)
    metrics = _empty_metrics()

    if observations.size == 0:
        return metrics

    errors = predictions - observations
    metrics["Bias"] = float(np.mean(errors))
    metrics["PBIAS"] = _percent_bias(errors, observations)
    metrics["NMAE1R"] = _nmae1r(errors, observations)

    if observations.size < _MIN_POINTS_FOR_FULL_METRICS:
        return metrics

    metrics["NSE"] = _nash_sutcliffe_efficiency(observations, predictions)
    metrics["RMSE"] = _root_mean_squared_error(errors)
    metrics["Corr"] = _spearman_correlation(observations, predictions)
    metrics["KGE"] = _kling_gupta_efficiency(observations, predictions)

    metrics["R2"] = metrics["Corr"] ** 2 if np.isfinite(metrics["Corr"]) else np.nan

    return metrics


def _empty_metrics() -> Dict[str, float]:
    return {name: np.nan for name in _METRIC_NAMES}


def _valid_pairs(y_true: ArrayLike, y_pred: ArrayLike) -> tuple[np.ndarray, np.ndarray]:
    observations = np.asarray(y_true, dtype=float).ravel()
    predictions = np.asarray(y_pred, dtype=float).ravel()

    if observations.shape != predictions.shape:
        raise ValueError(
            "y_true and y_pred must have the same number of elements after flattening."
        )

    valid_mask = np.isfinite(observations) & np.isfinite(predictions)
    return observations[valid_mask], predictions[valid_mask]


def _safe_divide(numerator: float, denominator: float) -> float:
    if not np.isfinite(denominator) or denominator == 0:
        return np.nan
    return float(numerator / denominator)


def _nmae1r(errors: np.ndarray, observations: np.ndarray) -> float:
    return _safe_divide(np.mean(np.abs(errors)), 1.0 + np.mean(observations))


def _percent_bias(errors: np.ndarray, observations: np.ndarray) -> float:
    return 100.0 * _safe_divide(np.sum(errors), np.sum(observations))


def _nash_sutcliffe_efficiency(
    observations: np.ndarray, predictions: np.ndarray
) -> float:
    numerator = np.sum((observations - predictions) ** 2)
    denominator = np.sum((observations - np.mean(observations)) ** 2)
    ratio = _safe_divide(numerator, denominator)
    if np.isnan(ratio):
        return np.nan
    return float(1.0 - ratio)


def _root_mean_squared_error(errors: np.ndarray) -> float:
    return float(np.sqrt(np.mean(errors**2)))


def _spearman_correlation(observations: np.ndarray, predictions: np.ndarray) -> float:
    observation_ranks = _rank_values(observations)
    prediction_ranks = _rank_values(predictions)
    return _pearson_correlation(observation_ranks, prediction_ranks)


def _kling_gupta_efficiency(
    observations: np.ndarray, predictions: np.ndarray
) -> float:
    if not (_has_variability(observations) and _has_variability(predictions)):
        return np.nan

    observation_mean = np.mean(observations)
    observation_std = np.std(observations)
    prediction_std = np.std(predictions)

    r = _pearson_correlation(predictions, observations)
    alpha = _safe_divide(prediction_std, observation_std)
    beta = _safe_divide(np.mean(predictions), observation_mean)

    if not np.all(np.isfinite([r, alpha, beta])):
        return np.nan

    distance = np.sqrt(
        (r - 1.0) ** 2 + (alpha - 1.0) ** 2 + (beta - 1.0) ** 2
    )
    return float(1.0 - distance)


def _has_variability(values: np.ndarray) -> bool:
    return values.size > 1 and not np.all(values == values[0])


def _rank_values(values: np.ndarray) -> np.ndarray:
    sorter = np.argsort(values, kind="mergesort")
    sorted_values = values[sorter]
    _, start_indices, counts = np.unique(
        sorted_values, return_index=True, return_counts=True
    )

    end_indices = start_indices + counts
    average_ranks = (start_indices + 1 + end_indices) / 2.0
    sorted_ranks = np.repeat(average_ranks, counts)

    ranks = np.empty(values.size, dtype=float)
    ranks[sorter] = sorted_ranks
    return ranks


def _pearson_correlation(first: np.ndarray, second: np.ndarray) -> float:
    if not (_has_variability(first) and _has_variability(second)):
        return np.nan

    corr = np.corrcoef(first, second)[0, 1]
    return float(corr) if np.isfinite(corr) else np.nan
