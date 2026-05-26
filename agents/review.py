import json
from .base import BaseAgent
from core.schema import Requirement, Architecture, GeneratedCode, ReviewResult, CodeIssue, IssueSeverity


SYSTEM_PROMPT = """你是一个资深的代码审查专家。对生成的代码进行全面评审。

你需要输出JSON格式，包含以下字段：
{
    "passed": true/false,
    "score": 0-100,
    "issues": [
        {
            "file": "文件路径",
            "line": null或行号,
            "severity": "critical/warning/info",
            "description": "问题描述",
            "suggestion": "修改建议"
        }
    ],
    "summary": "评审总结",
    "improvement_suggestions": ["建议1", "建议2"]
}

评审标准：
1. 代码正确性：是否能正确运行
2. 完整性：是否覆盖所有需求
3. 代码质量：是否遵循最佳实践
4. 安全性：是否有安全隐患
5. 可维护性：代码是否易于理解和修改

评分规则：
- 90-100: 优秀，可直接使用
- 70-89: 良好，需要小幅修改
- 60-69: 及格，需要较多修改
- 0-59: 不及格，需要重大修改

只输出JSON，不要有其他文字"""


class ReviewAgent(BaseAgent):
    def run(
        self,
        requirement: Requirement,
        architecture: Architecture,
        code: GeneratedCode,
    ) -> ReviewResult:
        self.log("开始代码评审")
        prompt = f"""项目：{requirement.project_name}
需求概要：{requirement.summary}

需求条目：
"""
        for item in requirement.items:
            prompt += f"- [{item.id}] {item.title}: {item.description}\n"
            prompt += f"  验收条件：{', '.join(item.acceptance_criteria)}\n"

        prompt += f"\n架构概述：{architecture.overview}\n"
        prompt += f"技术栈：{', '.join(architecture.tech_stack)}\n\n"

        prompt += "生成的代码：\n"
        for file in code.files:
            prompt += f"\n--- {file.path} ({file.language}) ---\n{file.content}\n"

        response = self._call_llm(SYSTEM_PROMPT, prompt)
        data = self._parse_json(response)
        review = ReviewResult(**data)
        self.log(f"评审完成，评分：{review.score}，是否通过：{review.passed}")
        return review

    def _fallback(self, system_prompt: str, user_prompt: str) -> str:
        return json.dumps({
            "passed": True,
            "score": 75,
            "issues": [
                {
                    "file": "backend/app.py",
                    "line": None,
                    "severity": "warning",
                    "description": "密码明文存储，存在安全风险",
                    "suggestion": "建议使用bcrypt等库对密码进行哈希处理"
                },
                {
                    "file": "backend/app.py",
                    "line": None,
                    "severity": "info",
                    "description": "缺少输入验证",
                    "suggestion": "建议添加请求参数验证，防止无效数据"
                }
            ],
            "summary": "代码基本功能完整，能够满足核心需求。存在一些安全隐患和代码质量问题，建议在生产环境部署前进行修改。",
            "improvement_suggestions": [
                "添加密码哈希处理",
                "添加输入参数验证",
                "添加日志记录",
                "添加单元测试"
            ]
        }, ensure_ascii=False)
