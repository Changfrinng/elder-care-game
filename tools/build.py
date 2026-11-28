#!/usr/bin/env python3
"""驗證關卡資料並打包進網頁原型。
用法：python3 tools/build.py
  1. 讀取 data/levels/week*.json，檢查節點連結、評分欄位與選項等級
  2. 產生 prototype/levels.js（供 index.html 離線載入，不需伺服器）
"""
import json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, "data/game_config.json"), encoding="utf-8"))
RATINGS = set(cfg["option_ratings"]); EMO = set(cfg["emotions"]); CH = set(cfg["characters"])
errors = []; levels = []
for f in sorted(glob.glob(os.path.join(ROOT, "data/levels/week*.json"))):
    L = json.load(open(f, encoding="utf-8")); lid = L["id"]
    for k in ["id","week","title","bloom","sel","scene","intro","start","nodes","sel_reflection","wellbeing_task","ai_reflection","rubric"]:
        if k not in L: errors.append(f"{lid}: 缺少欄位 {k}")
    nodes = L["nodes"]
    if L["start"] not in nodes: errors.append(f"{lid}: start 指向不存在節點")
    if not 3 <= len(nodes) <= 5: errors.append(f"{lid}: 決策節點數 {len(nodes)} 不在3–5之間")
    for nid, n in nodes.items():
        if n["speaker"] not in CH: errors.append(f"{lid}.{nid}: 未知角色 {n['speaker']}")
        if n.get("emotion") and n["emotion"] not in EMO: errors.append(f"{lid}.{nid}: 未知情緒 {n['emotion']}")
        if not any(o["rating"]=="best" for o in n["options"]): errors.append(f"{lid}.{nid}: 沒有最佳選項")
        for o in n["options"]:
            tag = f"{lid}.{nid}.{o['id']}"
            if o["rating"] not in RATINGS: errors.append(f"{tag}: 未知等級")
            if o.get("emotion") and o["emotion"] not in EMO: errors.append(f"{tag}: 未知情緒 {o['emotion']}")
            if o.get("retry"):
                if o["rating"]!="unsafe": errors.append(f"{tag}: retry 只用於 unsafe")
            elif o.get("next") not in list(nodes)+["end"]: errors.append(f"{tag}: next 無效 {o.get('next')}")
            if set(o["scores"]) != {"knowledge","higher_order","sel"}: errors.append(f"{tag}: scores 欄位不完整")
    levels.append(L)
if errors:
    print("\n".join(errors)); sys.exit(1)
know = json.load(open(os.path.join(ROOT, "data/knowledge.json"), encoding="utf-8"))
for w, k in know["weeks"].items():
    for v in k.get("videos", []):
        if v not in know["video_sources"]: errors.append(f"knowledge 第{w}週: 未知影片 {v}")
    for e in k.get("elders", []):
        if e not in know["elders"]: errors.append(f"knowledge 第{w}週: 未知長者 {e}")
if errors:
    print("\n".join(errors)); sys.exit(1)
survey = json.load(open(os.path.join(ROOT, "data/survey.json"), encoding="utf-8"))
ids = [it["id"] for it in survey["items"]]
if len(set(ids)) != len(ids): errors.append("survey: 題號重複")
dim_ids = {d["id"] for d in survey["dimensions"]}
for it in survey["items"]:
    if it["dimension"] not in dim_ids: errors.append(f"survey {it['id']}: 未知構面 {it['dimension']}")
for d in survey["dimensions"]:
    for q in d["items"]:
        if q not in ids: errors.append(f"survey 構面 {d['id']}: 未知題目 {q}")
if sorted(q for d in survey["dimensions"] for q in d["items"]) != sorted(ids): errors.append("survey: 構面題目與題目清單不一致")
if survey.get("post_unlock_level") and survey["post_unlock_level"] not in [l["id"] for l in levels]: errors.append("survey: post_unlock_level 不存在")
if errors:
    print("\n".join(errors)); sys.exit(1)
out = os.path.join(ROOT, "prototype/levels.js")
with open(out, "w", encoding="utf-8") as fp:
    fp.write("// 自動產生：python3 tools/build.py\n")
    fp.write("window.GAME_CONFIG = " + json.dumps(cfg, ensure_ascii=False) + ";\n")
    fp.write("window.GAME_LEVELS = " + json.dumps(levels, ensure_ascii=False) + ";\n")
    fp.write("window.GAME_KNOWLEDGE = " + json.dumps(know, ensure_ascii=False) + ";\n")
    fp.write("window.GAME_SURVEY = " + json.dumps(survey, ensure_ascii=False) + ";\n")
print(f"OK：{len(levels)} 個關卡、{sum(len(l['nodes']) for l in levels)} 個決策節點、問卷 {len(ids)} 題 → {out}")

# 3. 將資料內嵌進 prototype/index.html（可直接雙擊開啟，也可發佈成網頁）
tpl = open(os.path.join(ROOT, "prototype/template.html"), encoding="utf-8").read()
data = open(out, encoding="utf-8").read()
html = tpl.replace("<!--LEVELS-->", "<script>\n" + data + "</script>")
# 離線示範版：不載入 config.js（不登入、紀錄存在學生端，可複製JSON）
open(os.path.join(ROOT, "prototype/index.html"), "w", encoding="utf-8").write(html.replace("<!--CONFIG-->\n", ""))
# 正式部署版（Firebase Hosting 的 web/ 資料夾）：載入 config.js → Google登入＋行為紀錄寫入資料庫
web = "<!doctype html>\n<html lang=\"zh-Hant\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">\n" + html.replace("<!--CONFIG-->", "<script src=\"config.js\"></script>") + "\n</html>\n"
os.makedirs(os.path.join(ROOT, "web/lib"), exist_ok=True)
open(os.path.join(ROOT, "web/index.html"), "w", encoding="utf-8").write(web)
# 教師後台用的問卷定義（構面、題號），供 teacher.html 計算構面分數與 Cronbach's α
open(os.path.join(ROOT, "web/survey.js"), "w", encoding="utf-8").write("// 自動產生：python3 tools/build.py\nwindow.GAME_SURVEY = " + json.dumps(survey, ensure_ascii=False) + ";\n")
import shutil; shutil.copy(os.path.join(ROOT, "prototype/lib/three.min.js"), os.path.join(ROOT, "web/lib/three.min.js"))
print("已產生 prototype/index.html（離線示範版）與 web/index.html（正式部署版）")
