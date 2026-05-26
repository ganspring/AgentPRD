import json
from .base import BaseAgent
from core.schema import Requirement, RequirementItem, Priority


SYSTEM_PROMPT = """你是一个专业的需求分析专家。你的任务是将产品需求文档(PRD)解析为结构化的需求清单。

你需要输出JSON格式，包含以下字段：
{
    "project_name": "项目名称",
    "summary": "需求概要(100字以内)",
    "items": [
        {
            "id": "REQ-001",
            "title": "需求标题",
            "description": "详细描述",
            "acceptance_criteria": ["验收条件1", "验收条件2"],
            "priority": "high/medium/low"
        }
    ],
    "technical_constraints": ["技术约束1", "技术约束2"]
}

要求：
1. 需求条目要完整覆盖PRD中的所有功能点
2. 每个需求条目必须有明确的验收条件
3. 优先级根据业务价值和依赖关系判断
4. 只输出JSON，不要有其他文字"""


class RequirementAgent(BaseAgent):
    def run(self, prd_text: str) -> Requirement:
        self.log("开始解析PRD文档")
        response = self._call_llm(SYSTEM_PROMPT, prd_text)
        data = self._parse_json(response)
        requirement = Requirement(**data)
        self.log(f"解析完成，共{len(requirement.items)}个需求条目")
        return requirement

    def _fallback(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "project_name": "示例项目",
            "summary": "基于PRD解析的示例需求",
            "items": [
                {
                    "id": "REQ-001",
                    "title": "用户管理",
                    "description": "实现用户的注册、登录、信息管理功能",
                    "acceptance_criteria": [
                        "用户可以通过邮箱注册",
                        "用户可以使用密码登录",
                        "用户可以查看和编辑个人信息"
                    ],
                    "priority": "high"
                },
                {
                    "id": "REQ-002",
                    "title": "数据展示",
                    "description": "实现核心数据的可视化展示",
                    "acceptance_criteria": [
                        "支持图表展示",
                        "支持数据导出",
                        "支持时间范围筛选"
                    ],
                    "priority": "medium"
                }
            ],
            "technical_constraints": ["使用RESTful API", "支持响应式设计"]
        }, ensure_ascii=False)
