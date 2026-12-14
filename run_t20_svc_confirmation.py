#!/usr/bin/env python3
"""Confirmação final do SVC com seleção de limiar por custo 5:1."""
from __future__ import annotations
import argparse, csv, json, platform, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import matplotlib.pyplot as plt
import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.metrics import balanced_accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score, average_precision_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from src.read_data import read_data

SEEDS=[101,202,303,404,505]
THRESHOLDS=np.round(np.arange(0.05,0.951,0.01),2)

def make_model(seed:int)->Any:
    return Pipeline([("scaler",StandardScaler()),("model",SVC(kernel="rbf",C=2.0,probability=True,class_weight="balanced",random_state=seed))])

def metrics(y:np.ndarray,scores:np.ndarray,threshold:float)->dict[str,Any]:
    pred=(scores>=threshold).astype(int)
    cm=confusion_matrix(y,pred,labels=[0,1])
    tn,fp,fn,tp=map(int,cm.ravel())
    return {
        "threshold":float(threshold),
        "balanced_accuracy":float(balanced_accuracy_score(y,pred)),
        "f1":float(f1_score(y,pred,zero_division=0)),
        "precision":float(precision_score(y,pred,zero_division=0)),
        "recall_paf":float(recall_score(y,pred,zero_division=0)),
        "roc_auc":float(roc_auc_score(y,scores)),
        "average_precision":float(average_precision_score(y,scores)),
        "true_negatives":tn,"false_positives":fp,"false_negatives":fn,"true_positives":tp,
        "weighted_cost_5_to_1":float(5*fn+fp),
    }

def select_threshold(y:np.ndarray,scores:np.ndarray)->dict[str,Any]:
    candidates=[]
    for threshold in THRESHOLDS:
        m=metrics(y,scores,float(threshold))
        candidates.append(m)
    return min(candidates,key=lambda m:(m["weighted_cost_5_to_1"],-m["recall_paf"],abs(m["threshold"]-0.5)))

def run(data_path:str,output_path:str,csv_path:str,figure_path:str)->dict[str,Any]:
    rows=[]
    for seed in SEEDS:
        dataset=read_data(data_path,test_size=0.20,random_state=seed)
        X_train=np.asarray(dataset["X_train"],float); y_train=np.asarray(dataset["y_train"],int)
        X_test=np.asarray(dataset["X_test"],float); y_test=np.asarray(dataset["y_test"],int)
        splitter=StratifiedKFold(n_splits=5,shuffle=True,random_state=seed)
        template=make_model(seed)
        oof_scores=cross_val_predict(clone(template),X_train,y_train,cv=splitter,method="predict_proba",n_jobs=1)[:,1]
        selected=select_threshold(y_train,oof_scores)
        final=clone(template).fit(X_train,y_train)
        test_scores=final.predict_proba(X_test)[:,1]
        holdout=metrics(y_test,test_scores,selected["threshold"])
        default=metrics(y_test,test_scores,0.5)
        rows.append({"seed":seed,"train_samples":int(len(y_train)),"holdout_samples":int(len(y_test)),"selected_threshold":selected["threshold"],"train_oof_cost":selected["weighted_cost_5_to_1"],"train_oof_false_negatives":selected["false_negatives"],"train_oof_false_positives":selected["false_positives"],"holdout":holdout,"holdout_default_0_50":default})
    # Summary means and sums for the final candidate.
    h=[r["holdout"] for r in rows]; d=[r["holdout_default_0_50"] for r in rows]
    summary={"selected_threshold_mean":float(np.mean([r["selected_threshold"] for r in rows])),"selected_threshold_std":float(np.std([r["selected_threshold"] for r in rows],ddof=1)),"holdout_mean":{metric:float(np.mean([m[metric] for m in h])) for metric in ["balanced_accuracy","f1","precision","recall_paf","roc_auc","average_precision","weighted_cost_5_to_1"]},"holdout_sum_confusion":{"true_negatives":int(sum(m["true_negatives"] for m in h)),"false_positives":int(sum(m["false_positives"] for m in h)),"false_negatives":int(sum(m["false_negatives"] for m in h)),"true_positives":int(sum(m["true_positives"] for m in h)),"weighted_cost_5_to_1":int(sum(m["weighted_cost_5_to_1"] for m in h))},"default_0_50_mean":{metric:float(np.mean([m[metric] for m in d])) for metric in ["balanced_accuracy","f1","precision","recall_paf","weighted_cost_5_to_1"]}}
    output={"metadata":{"generated_at_utc":datetime.now(timezone.utc).isoformat(),"script":"run_t20_svc_confirmation.py","model":"SVC(kernel=rbf,C=2.0,probability=True,class_weight=balanced)","data_path":data_path,"seeds":SEEDS,"holdout_test_size":0.20,"threshold_selection":"minimize 5*FN + 1*FP on training out-of-fold probabilities","cv":"StratifiedKFold(n_splits=5, shuffle=True, random_state=seed) on training only","threshold_grid":[float(t) for t in THRESHOLDS],"cost_policy":{"false_negative_cost":5.0,"false_positive_cost":1.0}},"rows":rows,"summary":summary}
    Path(output_path).write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with Path(csv_path).open("w",newline="",encoding="utf-8") as f:
        fields=["seed","selected_threshold","train_oof_cost","train_oof_false_negatives","train_oof_false_positives","holdout_balanced_accuracy","holdout_f1","holdout_precision","holdout_recall_paf","holdout_false_positives","holdout_false_negatives","holdout_weighted_cost_5_to_1","default_balanced_accuracy","default_f1","default_recall_paf","default_weighted_cost_5_to_1"]
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for r in rows:
            h=r["holdout"]; d=r["holdout_default_0_50"]
            w.writerow({"seed":r["seed"],"selected_threshold":r["selected_threshold"],"train_oof_cost":r["train_oof_cost"],"train_oof_false_negatives":r["train_oof_false_negatives"],"train_oof_false_positives":r["train_oof_false_positives"],"holdout_balanced_accuracy":h["balanced_accuracy"],"holdout_f1":h["f1"],"holdout_precision":h["precision"],"holdout_recall_paf":h["recall_paf"],"holdout_false_positives":h["false_positives"],"holdout_false_negatives":h["false_negatives"],"holdout_weighted_cost_5_to_1":h["weighted_cost_5_to_1"],"default_balanced_accuracy":d["balanced_accuracy"],"default_f1":d["f1"],"default_recall_paf":d["recall_paf"],"default_weighted_cost_5_to_1":d["weighted_cost_5_to_1"]})
    x=np.arange(len(rows)); width=0.36
    fig,ax=plt.subplots(figsize=(11,5),constrained_layout=True)
    ax.bar(x-width/2,[r["holdout"]["weighted_cost_5_to_1"] for r in rows],width,label="Limiar 5:1 selecionado")
    ax.bar(x+width/2,[r["holdout_default_0_50"]["weighted_cost_5_to_1"] for r in rows],width,label="Limiar fixo 0,50")
    ax.set_xticks(x,[f"Semente {r['seed']}" for r in rows]); ax.set_ylabel("Custo observado: 5×FN + FP"); ax.set_title("Confirmação final do SVC — custo relativo 5:1"); ax.legend(); ax.grid(axis="y",alpha=.25)
    fig.savefig(figure_path,dpi=180); plt.close(fig)
    return output

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument("--data",default="data/data.csv"); p.add_argument("--output",default="results/t20_svc_confirmation.json"); p.add_argument("--csv",default="results/t20_svc_confirmation.csv"); p.add_argument("--figure",default="results/t20_svc_confirmation_cost.png"); a=p.parse_args(); out=run(a.data,a.output,a.csv,a.figure); print(json.dumps(out["summary"],ensure_ascii=False,indent=2))
if __name__=="__main__": main()
