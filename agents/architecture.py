import json
from .base import BaseAgent
from core.schema import Requirement, Architecture, ModuleDesign


SYSTEM_PROMPT = """你是一个资深的软件架构师。根据需求清单设计系统架构。

你需要输出JSON格式，包含以下字段：
{
    "overview": "架构概述(200字以内)",
    "modules": [
        {
            "name": "模块名称",
            "responsibility": "模块职责",
            "interfaces": ["接口1", "接口2"],
            "dependencies": ["依赖模块"]
        }
    ],
    "tech_stack": ["技术1", "技术2"],
    "data_flow": "数据流描述"
}

要求：
1. 模块划分要遵循单一职责原则
2. 接口定义要清晰明确
3. 技术栈选择要合理可行
4. 只输出JSON，不要有其他文字"""


class ArchitectureAgent(BaseAgent):
    def run(self, requirement: Requirement) -> Architecture:
        self.log("开始设计系统架构")
        prompt = f"项目：{requirement.project_name}\n概要：{requirement.summary}\n\n需求条目：\n"
        for item in requirement.items:
            prompt += f"- [{item.id}] {item.title}: {item.description}\n"
        if requirement.technical_constraints:
            prompt += f"\n技术约束：{', '.join(requirement.technical_constraints)}"

        response = self._call_llm(SYSTEM_PROMPT, prompt)
        data = self._parse_json(response)
        architecture = Architecture(**data)
        self.log(f"架构设计完成，共{len(architecture.modules)}个模块")
        return architecture

    def _fallback(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "overview": "采用前后端分离的MVC架构，前端使用React构建单页应用，后端使用Python Flask提供RESTful API，数据库使用PostgreSQL。",
            "modules": [
                {
                    "name": "用户模块",
                    "responsibility": "处理用户注册、登录、权限管理",
                    "interfaces": ["POST /api/auth/register", "POST /api/auth/login", "GET /api/users/me"],
                    "dependencies": ["数据库模块"]
                },
                {
                    "name": "数据模块",
                    "responsibility": "处理数据的CRUD操作和业务逻辑",
                    "interfaces": ["GET /api/data", "POST /api/data", "PUT /api/data/{id}"],
                    "dependencies": ["用户模块", "数据库模块"]
                },
                {
                    "name": "展示模块",
                    "responsibility": "数据可视化和报表生成",
                    "interfaces": ["GET /api/charts", "GET /api/reports"],
                    "dependencies": ["数据模块"]
                },
                {
                    "name": "数据库模块",
                    "responsibility": "数据持久化和查询优化",
                    "interfaces": ["Repository接口"],
                    "dependencies": []
                }
            ],
            "tech_stack": ["Python 3.11", "Flask", "PostgreSQL", "React", "TypeScript", "Docker"],
            "data_flow": "用户请求 -> API网关 -> 业务服务 -> 数据库 -> 返回响应"
        }, ensure_ascii=False)
