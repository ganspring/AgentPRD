import json
from .base import BaseAgent
from core.schema import Requirement, Architecture, GeneratedCode, FileContent


SYSTEM_PROMPT = """你是一个高级全栈开发工程师。根据需求和架构设计生成可运行的代码。

你需要输出JSON格式，包含以下字段：
{
    "files": [
        {
            "path": "文件路径",
            "content": "文件内容",
            "language": "编程语言"
        }
    ],
    "setup_instructions": "安装和配置说明",
    "usage_example": "使用示例"
}

要求：
1. 代码要完整可运行，不能有占位符
2. 要包含必要的错误处理
3. 要遵循最佳实践和设计模式
4. 要包含关键注释
5. 只输出JSON，不要有其他文字"""


class CodeGenAgent(BaseAgent):
    def run(self, requirement: Requirement, architecture: Architecture) -> GeneratedCode:
        self.log("开始生成代码")
        prompt = f"""项目：{requirement.project_name}
概要：{requirement.summary}

需求条目：
"""
        for item in requirement.items:
            prompt += f"- [{item.id}] {item.title}: {item.description}\n"

        prompt += f"\n架构概述：{architecture.overview}\n"
        prompt += f"技术栈：{', '.join(architecture.tech_stack)}\n\n"
        prompt += "模块设计：\n"
        for module in architecture.modules:
            prompt += f"- {module.name}: {module.responsibility}\n"
            prompt += f"  接口：{', '.join(module.interfaces)}\n"

        response = self._call_llm(SYSTEM_PROMPT, prompt)
        data = self._parse_json(response)
        code = GeneratedCode(**data)
        self.log(f"代码生成完成，共{len(code.files)}个文件")
        return code

    def _fallback(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "files": [
                {
                    "path": "backend/app.py",
                    "content": "from flask import Flask, jsonify, request\nfrom flask_cors import CORS\n\napp = Flask(__name__)\nCORS(app)\n\n# 模拟数据库\nusers_db = {}\ndata_db = {}\n\n@app.route('/api/auth/register', methods=['POST'])\ndef register():\n    data = request.get_json()\n    email = data.get('email')\n    if email in users_db:\n        return jsonify({'error': '用户已存在'}), 400\n    users_db[email] = {\n        'email': email,\n        'password': data.get('password'),\n        'name': data.get('name', '')\n    }\n    return jsonify({'message': '注册成功'}), 201\n\n@app.route('/api/auth/login', methods=['POST'])\ndef login():\n    data = request.get_json()\n    email = data.get('email')\n    password = data.get('password')\n    user = users_db.get(email)\n    if not user or user['password'] != password:\n        return jsonify({'error': '邮箱或密码错误'}), 401\n    return jsonify({'token': 'demo-token', 'user': {'email': email, 'name': user['name']}})\n\n@app.route('/api/data', methods=['GET'])\ndef get_data():\n    return jsonify(list(data_db.values()))\n\n@app.route('/api/data', methods=['POST'])\ndef create_data():\n    data = request.get_json()\n    data_id = str(len(data_db) + 1)\n    data['id'] = data_id\n    data_db[data_id] = data\n    return jsonify(data), 201\n\nif __name__ == '__main__':\n    app.run(debug=True, port=5000)\n",
                    "language": "python"
                },
                {
                    "path": "backend/requirements.txt",
                    "content": "flask>=3.0.0\nflask-cors>=4.0.0\n",
                    "language": "text"
                },
                {
                    "path": "frontend/index.html",
                    "content": "<!DOCTYPE html>\n<html lang=\"zh\">\n<head>\n    <meta charset=\"UTF-8\">\n    <title>数据平台</title>\n    <style>\n        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }\n        .form-group { margin-bottom: 15px; }\n        label { display: block; margin-bottom: 5px; }\n        input { width: 100%; padding: 8px; box-sizing: border-box; }\n        button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }\n        .data-list { margin-top: 20px; }\n        .data-item { padding: 10px; border: 1px solid #ddd; margin-bottom: 10px; }\n    </style>\n</head>\n<body>\n    <h1>数据管理平台</h1>\n    <div id=\"auth-section\">\n        <h2>登录</h2>\n        <div class=\"form-group\">\n            <label>邮箱</label>\n            <input type=\"email\" id=\"email\">\n        </div>\n        <div class=\"form-group\">\n            <label>密码</label>\n            <input type=\"password\" id=\"password\">\n        </div>\n        <button onclick=\"login()\">登录</button>\n        <button onclick=\"register()\">注册</button>\n    </div>\n    <div id=\"main-section\" style=\"display:none\">\n        <h2>数据列表</h2>\n        <button onclick=\"loadData()\">刷新数据</button>\n        <div id=\"data-list\" class=\"data-list\"></div>\n    </div>\n    <script>\n        const API = 'http://localhost:5000';\n        async function register() {\n            const res = await fetch(API+'/api/auth/register', {\n                method: 'POST',\n                headers: {'Content-Type': 'application/json'},\n                body: JSON.stringify({email: email.value, password: password.value})\n            });\n            alert(res.ok ? '注册成功' : '注册失败');\n        }\n        async function login() {\n            const res = await fetch(API+'/api/auth/login', {\n                method: 'POST',\n                headers: {'Content-Type': 'application/json'},\n                body: JSON.stringify({email: email.value, password: password.value})\n            });\n            if (res.ok) {\n                document.getElementById('auth-section').style.display = 'none';\n                document.getElementById('main-section').style.display = 'block';\n                loadData();\n            } else {\n                alert('登录失败');\n            }\n        }\n        async function loadData() {\n            const res = await fetch(API+'/api/data');\n            const data = await res.json();\n            document.getElementById('data-list').innerHTML = data.map(d => `<div class=\"data-item\">${JSON.stringify(d)}</div>`).join('');\n        }\n    </script>\n</body>\n</html>",
                    "language": "html"
                }
            ],
            "setup_instructions": "1. 后端：cd backend && pip install -r requirements.txt && python app.py\n2. 前端：直接在浏览器中打开 frontend/index.html",
            "usage_example": "1. 打开前端页面\n2. 点击注册创建账号\n3. 使用注册的账号登录\n4. 查看和管理数据"
        }, ensure_ascii=False)
