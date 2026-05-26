import os
import json
from flask import Flask, request, jsonify, render_template, Response
from flask_cors import CORS
from dotenv import load_dotenv
from core.schema import PipelineState, PipelineStage
from core.orchestrator import PipelineOrchestrator

load_dotenv()

app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)

pipeline_states: dict[str, PipelineState] = {}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/pipeline/start", methods=["POST"])
def start_pipeline():
    data = request.get_json()
    prd_text = data.get("prd_text", "")
    if not prd_text:
        return jsonify({"error": "请输入PRD文档内容"}), 400

    import uuid
    pipeline_id = str(uuid.uuid4())[:8]
    state = PipelineState(prd_text=prd_text, stage=PipelineStage.INPUT)
    pipeline_states[pipeline_id] = state

    orchestrator = PipelineOrchestrator()
    final_state = orchestrator.run(prd_text)
    pipeline_states[pipeline_id] = final_state

    return jsonify({
        "pipeline_id": pipeline_id,
        "state": final_state.model_dump(),
    })


@app.route("/api/pipeline/step", methods=["POST"])
def step_pipeline():
    data = request.get_json()
    pipeline_id = data.get("pipeline_id")
    if not pipeline_id or pipeline_id not in pipeline_states:
        return jsonify({"error": "无效的pipeline_id"}), 400

    state = pipeline_states[pipeline_id]
    if state.stage == PipelineStage.DONE or state.stage == PipelineStage.ERROR:
        return jsonify({"state": state.model_dump()})

    orchestrator = PipelineOrchestrator()
    new_state = orchestrator.run_step(state)
    pipeline_states[pipeline_id] = new_state

    return jsonify({"state": new_state.model_dump()})


@app.route("/api/pipeline/status/<pipeline_id>", methods=["GET"])
def get_status(pipeline_id: str):
    if pipeline_id not in pipeline_states:
        return jsonify({"error": "未找到该pipeline"}), 404
    return jsonify({"state": pipeline_states[pipeline_id].model_dump()})


@app.route("/api/demo", methods=["GET"])
def demo():
    demo_prd = """# 任务管理系统 PRD

## 项目背景
团队需要一个轻量级的任务管理工具，用于日常工作任务的分配、跟踪和协作。

## 核心功能

### 1. 任务管理
- 创建任务：支持设置标题、描述、优先级、截止日期
- 编辑任务：修改任务信息
- 删除任务：软删除，支持恢复
- 任务状态：待办、进行中、已完成

### 2. 用户管理
- 用户注册：邮箱注册
- 用户登录：密码登录
- 个人中心：查看和编辑个人信息

### 3. 任务看板
- 看板视图：按状态分列展示任务
- 拖拽排序：支持任务拖拽改变状态
- 筛选功能：按优先级、负责人筛选

## 非功能需求
- 响应时间：页面加载 < 2秒
- 并发支持：支持50人同时在线
- 数据安全：密码加密存储
"""
    return jsonify({"prd_text": demo_prd})


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
