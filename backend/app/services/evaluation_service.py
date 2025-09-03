from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from app.database.models import TrainingSession, SessionMessage, AnswerEvaluation, ScenarioQuestion
from app.services.ai_service import ai_service
import logging
import statistics

logger = logging.getLogger(__name__)

class EvaluationService:
    def __init__(self):
        pass

    async def evaluate_session(
        self, 
        session_id: int, 
        db: Session
    ) -> Dict[str, Any]:
        """Комплексная оценка тренировочной сессии"""

        try:
            # Получаем данные сессии
            session = db.query(TrainingSession).filter(
                TrainingSession.id == session_id
            ).first()

            if not session:
                return {"success": False, "error": "Сессия не найдена"}

            # Получаем все сообщения сессии
            messages = db.query(SessionMessage).filter(
                SessionMessage.session_id == session_id
            ).order_by(SessionMessage.timestamp).all()

            # Группируем ответы пользователя по вопросам
            user_answers = []
            current_question = None

            for message in messages:
                if message.message_type == "question":
                    current_question = message.question_id
                elif message.message_type == "answer" and message.is_user_message:
                    if current_question:
                        user_answers.append({
                            "question_id": current_question,
                            "answer": message.content,
                            "timestamp": message.timestamp
                        })

            # Оцениваем каждый ответ
            evaluations = []
            for answer_data in user_answers:
                evaluation = await self._evaluate_single_answer(
                    answer_data, db
                )
                if evaluation["success"]:
                    evaluations.append(evaluation["evaluation"])

            # Создаем общую оценку сессии
            overall_evaluation = self._calculate_overall_evaluation(evaluations)

            # Генерируем персонализированные рекомендации
            recommendations = self._generate_simple_recommendations(evaluations)

            # Сохраняем результаты в базу
            final_evaluation = AnswerEvaluation(
                session_id=session_id,
                criteria_scores=overall_evaluation["criteria_scores"],
                total_score=overall_evaluation["total_score"],
                feedback=overall_evaluation["feedback"],
                recommendations=recommendations
            )

            db.add(final_evaluation)
            db.commit()

            return {
                "success": True,
                "evaluation": {
                    "total_score": overall_evaluation["total_score"],
                    "criteria_scores": overall_evaluation["criteria_scores"],
                    "feedback": overall_evaluation["feedback"],
                    "recommendations": recommendations,
                    "individual_evaluations": evaluations
                }
            }

        except Exception as e:
            logger.error(f"Ошибка при оценке сессии: {e}")
            return {"success": False, "error": str(e)}

    async def _evaluate_single_answer(
        self, 
        answer_data: Dict, 
        db: Session
    ) -> Dict[str, Any]:
        """Оценка отдельного ответа пользователя"""

        try:
            # Получаем данные вопроса
            question = db.query(ScenarioQuestion).filter(
                ScenarioQuestion.id == answer_data["question_id"]
            ).first()

            if not question:
                return {"success": False, "error": "Вопрос не найден"}

            # Получаем критерии оценки
            criteria = question.criteria if question.criteria else ["Общая оценка"]

            # Используем AI для оценки ответа
            ai_evaluation = await ai_service.evaluate_answer(
                question=question.question_text,
                user_answer=answer_data["answer"],
                best_answer=question.best_answer or "",
                criteria=criteria
            )

            if ai_evaluation["success"]:
                evaluation_data = ai_evaluation["evaluation"]

                return {
                    "success": True,
                    "evaluation": {
                        "question_id": answer_data["question_id"],
                        "question_text": question.question_text,
                        "user_answer": answer_data["answer"],
                        "scores": evaluation_data.get("scores", {}),
                        "total_score": evaluation_data.get("total_score", 3),
                        "feedback": evaluation_data.get("feedback", ""),
                        "strengths": evaluation_data.get("strengths", []),
                        "improvements": evaluation_data.get("improvements", []),
                        "skill": question.skill
                    }
                }
            else:
                # Fallback оценка
                return {
                    "success": True,
                    "evaluation": {
                        "question_id": answer_data["question_id"],
                        "question_text": question.question_text,
                        "user_answer": answer_data["answer"],
                        "scores": {"Общая оценка": 3},
                        "total_score": 3,
                        "feedback": "Ответ принят. Продолжайте тренировку.",
                        "strengths": ["Участие в диалоге"],
                        "improvements": ["Развитие навыков"],
                        "skill": question.skill
                    }
                }

        except Exception as e:
            logger.error(f"Ошибка при оценке ответа: {e}")
            return {"success": False, "error": str(e)}

    def _calculate_overall_evaluation(
        self, 
        evaluations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Расчет общей оценки сессии"""

        if not evaluations:
            return {
                "total_score": 0,
                "criteria_scores": {},
                "feedback": "Недостаточно данных для оценки"
            }

        # Собираем все оценки по критериям
        all_criteria_scores = {}
        total_scores = []

        for evaluation in evaluations:
            scores = evaluation.get("scores", {})
            total_scores.append(evaluation.get("total_score", 0))

            for criterion, score in scores.items():
                if criterion not in all_criteria_scores:
                    all_criteria_scores[criterion] = []
                all_criteria_scores[criterion].append(score)

        # Вычисляем средние значения
        avg_criteria_scores = {}
        for criterion, scores in all_criteria_scores.items():
            avg_criteria_scores[criterion] = round(statistics.mean(scores), 2)

        overall_score = round(statistics.mean(total_scores), 2) if total_scores else 0

        # Генерируем общую обратную связь
        feedback = self._generate_overall_feedback(overall_score, avg_criteria_scores)

        return {
            "total_score": overall_score,
            "criteria_scores": avg_criteria_scores,
            "feedback": feedback
        }

    def _generate_overall_feedback(
        self,
        overall_score: float,
        criteria_scores: Dict[str, float]
    ) -> str:
        """Генерация общей обратной связи"""

        feedback_parts = []

        # Общая оценка
        if overall_score >= 4.5:
            feedback_parts.append("Отличная работа! Вы продемонстрировали высокий уровень владения навыками.")
        elif overall_score >= 3.5:
            feedback_parts.append("Хорошая работа! У вас есть сильная база, которую можно развивать дальше.")
        elif overall_score >= 2.5:
            feedback_parts.append("Удовлетворительный результат. Есть области для улучшения.")
        else:
            feedback_parts.append("Результат требует внимания. Рекомендуется дополнительная практика.")

        # Анализ по критериям
        strong_criteria = [k for k, v in criteria_scores.items() if v >= 4.0]
        weak_criteria = [k for k, v in criteria_scores.items() if v < 3.0]

        if strong_criteria:
            feedback_parts.append(f"Сильные стороны: {', '.join(strong_criteria).lower()}.")

        if weak_criteria:
            feedback_parts.append(f"Области для развития: {', '.join(weak_criteria).lower()}.")

        return " ".join(feedback_parts)

    def _generate_simple_recommendations(self, evaluations: List[Dict[str, Any]]) -> str:
        """Генерация простых рекомендаций"""

        if not evaluations:
            return "Завершите больше вопросов для получения персонализированных рекомендаций."

        # Собираем все области для улучшения
        all_improvements = []
        all_skills = []

        for evaluation in evaluations:
            all_improvements.extend(evaluation.get("improvements", []))
            if evaluation.get("skill"):
                all_skills.append(evaluation["skill"])

        recommendations = ["Рекомендации по развитию:"]

        if all_skills:
            unique_skills = list(set(all_skills))
            recommendations.append(f"Продолжайте развивать навыки: {', '.join(unique_skills)}.")

        if all_improvements:
            unique_improvements = list(set(all_improvements))[:3]  # Топ 3
            for i, improvement in enumerate(unique_improvements, 1):
                recommendations.append(f"{i}. {improvement}")

        recommendations.append("Практикуйтесь регулярно для улучшения результатов.")

        return " ".join(recommendations)

# Singleton instance
evaluation_service = EvaluationService()
