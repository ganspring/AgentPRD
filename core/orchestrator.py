from typing import Callable, Optional
from core.schema import PipelineState, PipelineStage
from agents import RequirementAgent, ArchitectureAgent, CodeGenAgent, ReviewAgent


class PipelineOrchestrator:
    def __init__(self, on_progress: Optional[Callable[[PipelineState], None]] = None):
        self.requirement_agent = RequirementAgent()
        self.architecture_agent = ArchitectureAgent()
        self.code_gen_agent = CodeGenAgent()
        self.review_agent = ReviewAgent()
        self.on_progress = on_progress

    def _update_state(self, state: PipelineState):
        if self.on_progress:
            self.on_progress(state)

    def _log(self, state: PipelineState, message: str):
        state.logs.append(message)
        self._update_state(state)

    def run(self, prd_text: str) -> PipelineState:
        state = PipelineState(prd_text=prd_text)

        try:
            # 阶段1: 需求解析
            state.stage = PipelineStage.REQUIREMENT
            self._log(state, "开始解析PRD文档...")
            state.requirement = self.requirement_agent.run(prd_text=prd_text)
            self._log(state, f"需求解析完成，共{len(state.requirement.items)}个需求条目")

            # 阶段2: 架构设计
            state.stage = PipelineStage.ARCHITECTURE
            self._log(state, "开始设计系统架构...")
            state.architecture = self.architecture_agent.run(requirement=state.requirement)
            self._log(state, f"架构设计完成，共{len(state.architecture.modules)}个模块")

            # 阶段3-5: 代码生成和评审迭代
            while state.iteration_count < state.max_iterations:
                # 代码生成
                state.stage = PipelineStage.CODE_GEN
                self._log(state, f"开始生成代码（第{state.iteration_count + 1}轮）...")
                state.code = self.code_gen_agent.run(
                    requirement=state.requirement,
                    architecture=state.architecture
                )
                self._log(state, f"代码生成完成，共{len(state.code.files)}个文件")

                # 评审
                state.stage = PipelineStage.REVIEW
                self._log(state, "开始代码评审...")
                state.review = self.review_agent.run(
                    requirement=state.requirement,
                    architecture=state.architecture,
                    code=state.code
                )
                self._log(state, f"评审完成，评分：{state.review.score}")

                # 检查是否通过
                if state.review.passed and state.review.score >= 70:
                    self._log(state, "代码评审通过！")
                    break

                # 迭代优化
                state.iteration_count += 1
                if state.iteration_count < state.max_iterations:
                    state.stage = PipelineStage.ITERATION
                    self._log(state, f"代码需要优化，开始第{state.iteration_count + 1}轮迭代...")
                    self._log(state, f"优化建议：{'; '.join(state.review.improvement_suggestions)}")

            # 完成
            state.stage = PipelineStage.DONE
            self._log(state, "流程完成！")

        except Exception as e:
            state.stage = PipelineStage.ERROR
            state.error = str(e)
            self._log(state, f"发生错误：{str(e)}")

        return state

    def run_step(self, state: PipelineState) -> PipelineState:
        try:
            if state.stage == PipelineStage.INPUT:
                state.stage = PipelineStage.REQUIREMENT
                self._log(state, "开始解析PRD文档...")
                state.requirement = self.requirement_agent.run(prd_text=state.prd_text)
                self._log(state, f"需求解析完成，共{len(state.requirement.items)}个需求条目")

            elif state.stage == PipelineStage.REQUIREMENT:
                state.stage = PipelineStage.ARCHITECTURE
                self._log(state, "开始设计系统架构...")
                state.architecture = self.architecture_agent.run(requirement=state.requirement)
                self._log(state, f"架构设计完成，共{len(state.architecture.modules)}个模块")

            elif state.stage == PipelineStage.ARCHITECTURE:
                state.stage = PipelineStage.CODE_GEN
                self._log(state, f"开始生成代码（第{state.iteration_count + 1}轮）...")
                state.code = self.code_gen_agent.run(
                    requirement=state.requirement,
                    architecture=state.architecture
                )
                self._log(state, f"代码生成完成，共{len(state.code.files)}个文件")

            elif state.stage == PipelineStage.CODE_GEN:
                state.stage = PipelineStage.REVIEW
                self._log(state, "开始代码评审...")
                state.review = self.review_agent.run(
                    requirement=state.requirement,
                    architecture=state.architecture,
                    code=state.code
                )
                self._log(state, f"评审完成，评分：{state.review.score}")

                if state.review.passed and state.review.score >= 70:
                    self._log(state, "代码评审通过！")
                    state.stage = PipelineStage.DONE
                else:
                    state.iteration_count += 1
                    if state.iteration_count >= state.max_iterations:
                        self._log(state, "达到最大迭代次数，流程结束")
                        state.stage = PipelineStage.DONE
                    else:
                        state.stage = PipelineStage.ITERATION
                        self._log(state, f"代码需要优化，准备第{state.iteration_count + 1}轮迭代...")

            elif state.stage == PipelineStage.ITERATION:
                state.stage = PipelineStage.CODE_GEN
                self._log(state, f"开始第{state.iteration_count + 1}轮代码优化...")
                state.code = self.code_gen_agent.run(
                    requirement=state.requirement,
                    architecture=state.architecture
                )
                self._log(state, f"代码优化完成，共{len(state.code.files)}个文件")

        except Exception as e:
            state.stage = PipelineStage.ERROR
            state.error = str(e)
            self._log(state, f"发生错误：{str(e)}")

        return state
