from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class RequirementItem(BaseModel):
    id: str = Field(description="需求ID")
    title: str = Field(description="需求标题")
    description: str = Field(description="需求描述")
    acceptance_criteria: List[str] = Field(description="验收条件")
    priority: Priority = Field(description="优先级")


class Requirement(BaseModel):
    project_name: str = Field(description="项目名称")
    summary: str = Field(description="需求概要")
    items: List[RequirementItem] = Field(description="需求条目列表")
    technical_constraints: List[str] = Field(default_factory=list, description="技术约束")


class ModuleDesign(BaseModel):
    name: str = Field(description="模块名称")
    responsibility: str = Field(description="模块职责")
    interfaces: List[str] = Field(description="接口定义")
    dependencies: List[str] = Field(default_factory=list, description="依赖模块")


class Architecture(BaseModel):
    overview: str = Field(description="架构概述")
    modules: List[ModuleDesign] = Field(description="模块设计")
    tech_stack: List[str] = Field(description="技术栈")
    data_flow: str = Field(description="数据流描述")


class FileContent(BaseModel):
    path: str = Field(description="文件路径")
    content: str = Field(description="文件内容")
    language: str = Field(description="编程语言")


class GeneratedCode(BaseModel):
    files: List[FileContent] = Field(description="生成的文件列表")
    setup_instructions: str = Field(description="安装说明")
    usage_example: str = Field(description="使用示例")


class IssueSeverity(str, Enum):
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class CodeIssue(BaseModel):
    file: str = Field(description="问题文件")
    line: Optional[int] = Field(description="问题行号")
    severity: IssueSeverity = Field(description="严重程度")
    description: str = Field(description="问题描述")
    suggestion: str = Field(description="修改建议")


class ReviewResult(BaseModel):
    passed: bool = Field(description="是否通过评审")
    score: int = Field(ge=0, le=100, description="评分(0-100)")
    issues: List[CodeIssue] = Field(description="问题列表")
    summary: str = Field(description="评审总结")
    improvement_suggestions: List[str] = Field(description="改进建议")


class PipelineStage(str, Enum):
    INPUT = "input"
    REQUIREMENT = "requirement"
    ARCHITECTURE = "architecture"
    CODE_GEN = "code_gen"
    REVIEW = "review"
    ITERATION = "iteration"
    DONE = "done"
    ERROR = "error"


class PipelineState(BaseModel):
    stage: PipelineStage = Field(default=PipelineStage.INPUT, description="当前阶段")
    prd_text: str = Field(default="", description="原始PRD文本")
    requirement: Optional[Requirement] = Field(default=None, description="解析后的需求")
    architecture: Optional[Architecture] = Field(default=None, description="架构设计")
    code: Optional[GeneratedCode] = Field(default=None, description="生成的代码")
    review: Optional[ReviewResult] = Field(default=None, description="评审结果")
    iteration_count: int = Field(default=0, description="迭代次数")
    max_iterations: int = Field(default=3, description="最大迭代次数")
    error: Optional[str] = Field(default=None, description="错误信息")
    logs: List[str] = Field(default_factory=list, description="执行日志")
