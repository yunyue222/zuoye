import json
import threading
from pathlib import Path
from typing import List, Dict

# 持久化文件路径
SCORE_FILE = "scores_data.json"
# 线程锁：防止多老师并发写入冲突
DATA_LOCK = threading.Lock()


class SubjectConfig:
    """学科配置类：存储每门课满分、等级划分、优秀分数线"""
    # 预设三科标准：满分、优秀线、等级分段[(下限,等级名),...]
    SUBJECT_RULES = {
        "语文": {
            "full_score": 150,
            "excellent_line": 120,
            "level_rule": [(135, "A优秀"), (120, "B良好"), (90, "C及格"), (0, "D不及格")]
        },
        "数学": {
            "full_score": 150,
            "excellent_line": 120,
            "level_rule": [(130, "A优秀"), (110, "B良好"), (90, "C及格"), (0, "D不及格")]
        },
        "英语": {
            "full_score": 120,
            "excellent_line": 96,
            "level_rule": [(108, "A优秀"), (96, "B良好"), (72, "C及格"), (0, "D不及格")]
        }
    }

    @classmethod
    def get_subject_info(cls, subject: str) -> dict:
        """获取指定学科全部规则"""
        if subject not in cls.SUBJECT_RULES:
            raise ValueError(f"不支持的学科：{subject}，仅支持{list(cls.SUBJECT_RULES.keys())}")
        return cls.SUBJECT_RULES[subject]

    @classmethod
    def get_score_level(cls, subject: str, score: float) -> str:
        """根据分数计算成绩等级"""
        rule = cls.get_subject_info(subject)["level_rule"]
        for score_min, level_name in rule:
            if score >= score_min:
                return level_name
        return "E无效分数"


class ScoreManager:
    """教务成绩管理核心类：并发录入、持久化、统计分析"""
    def __init__(self):
        # 初始化文件不存在则创建空数据
        if not Path(SCORE_FILE).exists():
            self._save_data([])

    def _load_data(self) -> List[Dict]:
        """读取本地持久化数据（加锁保证安全）"""
        with DATA_LOCK:
            with open(SCORE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)

    def _save_data(self, data: List[Dict]):
        """写入本地文件（加锁防止并发覆盖）"""
        with DATA_LOCK:
            with open(SCORE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

    def add_single_score(self, teacher: str, student_id: str, subject: str, score: float):
        """单条成绩录入，自动计算等级"""
        sub_info = SubjectConfig.get_subject_info(subject)
        if not (0 <= score <= sub_info["full_score"]):
            raise ValueError(f"{subject}满分{sub_info['full_score']}，分数超出范围！")

        data = self._load_data()
        record = {
            "teacher": teacher,
            "student_id": student_id,
            "subject": subject,
            "score": score,
            "level": SubjectConfig.get_score_level(subject, score)
        }
        data.append(record)
        self._save_data(data)
        print(f"【教师{teacher}】学生{student_id} {subject}成绩录入完成")

    def batch_import(self, teacher: str, batch_list: List[dict]):
        """批量录入成绩，batch_list格式：[{"student_id":"001","subject":"语文","score":125},...]"""
        data = self._load_data()
        for item in batch_list:
            sid = item["student_id"]
            sub = item["subject"]
            scr = item["score"]
            sub_info = SubjectConfig.get_subject_info(sub)
            if not (0 <= scr <= sub_info["full_score"]):
                raise ValueError(f"{sub}满分{sub_info['full_score']}，学生{sid}分数非法")

            record = {
                "teacher": teacher,
                "student_id": sid,
                "subject": sub,
                "score": scr,
                "level": SubjectConfig.get_score_level(sub, scr)
            }
            data.append(record)
        self._save_data(data)
        print(f"【教师{teacher}】批量录入{len(batch_list)}条成绩完成")

    def subject_statistics(self, subject: str) -> dict:
        """单科批量统计：总人数、平均分、优秀人数、优秀率、各等级人数"""
        sub_info = SubjectConfig.get_subject_info(subject)
        all_data = self._load_data()
        # 过滤当前学科所有成绩
        sub_records = [r for r in all_data if r["subject"] == subject]
        if not sub_records:
            return {"提示": f"{subject}暂无成绩数据"}

        total_count = len(sub_records)
        score_sum = sum(r["score"] for r in sub_records)
        avg_score = round(score_sum / total_count, 2)
        excellent_count = sum(1 for r in sub_records if r["score"] >= sub_info["excellent_line"])
        excellent_rate = round(excellent_count / total_count * 100, 2)

        # 统计各等级人数
        level_count = {}
        for r in sub_records:
            lv = r["level"]
            level_count[lv] = level_count.get(lv, 0) + 1

        return {
            "学科": subject,
            "总参考人数": total_count,
            "平均分": avg_score,
            "优秀人数": excellent_count,
            "优秀率(%)": excellent_rate,
            "各等级人数分布": level_count
        }


# ---------------------- 测试演示代码 ----------------------
def teacher_work(manager: ScoreManager, teacher_name: str):
    """模拟单个老师并发录入成绩的工作函数，用于多线程测试并发安全"""
    batch = [
        {"student_id": f"S{teacher_name[-1]}-01", "subject": "语文", "score": 128},
        {"student_id": f"S{teacher_name[-1]}-02", "subject": "数学", "score": 115},
        {"student_id": f"S{teacher_name[-1]}-03", "subject": "英语", "score": 92}
    ]
    manager.batch_import(teacher_name, batch)


if __name__ == "__main__":
    # 初始化成绩管理器
    score_sys = ScoreManager()

    # 1. 模拟3名老师同时并发录入（多线程测试数据冲突防护）
    print("===== 模拟多名老师并发录入成绩 =====")
    thread_list = []
    for t_name in ["张老师", "李老师", "王老师"]:
        t = threading.Thread(target=teacher_work, args=(score_sys, t_name))
        thread_list.append(t)
        t.start()
    for t in thread_list:
        t.join()

    # 2. 单科统计、计算优秀率
    print("\n===== 语文成绩统计报表 =====")
    chinese_report = score_sys.subject_statistics("语文")
    for k, v in chinese_report.items():
        print(f"{k}: {v}")

    print("\n===== 数学成绩统计报表 =====")
    math_report = score_sys.subject_statistics("数学")
    for k, v in math_report.items():
        print(f"{k}: {v}")

    print("\n===== 英语成绩统计报表 =====")
    english_report = score_sys.subject_statistics("英语")
    for k, v in english_report.items():
        print(f"{k}: {v}")