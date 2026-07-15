import threading
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from abc import ABC


class AIModel(ABC):
    def __init__(self, name: str, model_type: str):
        self.name = name
        self.model_type = model_type

    def predict(self, input_data: str):
        raise NotImplementedError("子类必须重写predict推理方法")


class TextModel(AIModel):
    def predict(self, input_data: str):
        start = datetime.now()
        time.sleep(1)  # 模拟文本推理耗时1s
        end = datetime.now()
        cost = (end - start).total_seconds()
        result = f"【文本推理】{self.name} 输入：{input_data} 文本解析完成"
        return result, cost


class ImageModel(AIModel):
    def predict(self, input_data: str):
        start = datetime.now()
        time.sleep(2)  # 模拟图像推理耗时2s
        end = datetime.now()
        cost = (end - start).total_seconds()
        result = f"【图像推理】{self.name} 图片路径：{input_data} 物体识别完成"
        return result, cost


class AudioModel(AIModel):
    def predict(self, input_data: str):
        start = datetime.now()
        time.sleep(1.5)  # 语音推理1.5s
        end = datetime.now()
        cost = (end - start).total_seconds()
        result = f"【语音推理】{self.name} 音频文件：{input_data} 语音转文字完成"
        return result, cost


class Scheduler:
    def __init__(self):
        self.records = []  # 存储每条任务执行记录字典
        self.lock = threading.Lock()  # 多线程共享列表写入锁

    def _run_one(self, model: AIModel, task_input: str, task_id: int):
        res, single_cost = model.predict(task_input)
        record = {
            "task_id": task_id,
            "model_name": model.name,
            "model_type": model.model_type,
            "input": task_input,
            "infer_result": res,
            "single_cost": round(single_cost, 2)
        }
        # with自动获取释放锁，防止异常死锁
        with self.lock:
            self.records.append(record)

    def run_serial(self, task_list: list):
        self.records.clear()
        task_id = 1
        for model, data in task_list:
            self._run_one(model, data, task_id)
            task_id += 1

    def run_concurrent(self, task_list: list):
        self.records.clear()
        threads = []
        task_id = 1
        for model, data in task_list:
            t = threading.Thread(target=self._run_one, args=(model, data, task_id))
            threads.append(t)
            t.start()
            task_id += 1
        # 阻塞等待所有线程执行完毕
        for t in threads:
            t.join()

    def run_thread_pool(self, task_list: list):
        self.records.clear()
        task_args = []
        task_id = 1
        for model, data in task_list:
            task_args.append((model, data, task_id))
            task_id += 1
        # 最大工作线程等于任务总数
        with ThreadPoolExecutor(max_workers=len(task_args)) as executor:
            futures = [executor.submit(self._run_one, *arg) for arg in task_args]
            # 等待所有任务完成
            for future in futures:
                future.result()

    def report(self):
        print("=" * 80)
        print("任务执行明细报表")
        print("=" * 80)
        for item in self.records:
            print(f"任务编号：{item['task_id']:2d} | 模型：{item['model_name']:<8} | "
                  f"类型：{item['model_type']:<6} | 单次推理耗时：{item['single_cost']}s")
            print(f"输入内容：{item['input']}")
            print(f"推理结果：{item['infer_result']}\n")
        print("=" * 80)

    def save_report(self, serial_total: float, concurrent_total: float, save_path="report.txt"):
        save_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        save_lines = [
            f"AI调度性能报告 | 生成时间：{save_time}",
            "-" * 70,
            f"串行全局总耗时：{serial_total:.2f} s",
            f"并发全局总耗时：{concurrent_total:.2f} s",
            f"并发节省时长：{serial_total - concurrent_total:.2f} s",
            f"加速比：{serial_total / concurrent_total:.2f}",
            "-" * 70,
            "任务明细："
        ]
        for item in self.records:
            line = (f"任务{item['task_id']} | {item['model_name']}({item['model_type']}) "
                    f"单次耗时{item['single_cost']}s | 输入：{item['input']}")
            save_lines.append(line)
        with open(save_path, "w", encoding="utf-8") as f:
            f.write("\n".join(save_lines))
        print(f"\n性能报表已写入 {save_path}")


def main():
    # 1. 初始化各类模型
    text_bert = TextModel("BERT", "text")
    text_gpt = TextModel("GPT", "text")
    image_resnet = ImageModel("ResNet50", "image")
    image_yolo = ImageModel("YOLOv8", "image")
    audio_wav2vec = AudioModel("Wav2Vec", "audio")
    audio_whisper = AudioModel("Whisper", "audio")

    # 2. 构造≥6条混合任务（共6条，文本+图像+语音混合）
    task_queue = [
        (text_bert, "今天天气怎么样？"),
        (image_resnet, "./img/cat.jpg"),
        (audio_wav2vec, "./audio/voice1.wav"),
        (text_gpt, "解释多线程锁作用"),
        (image_yolo, "./img/car.jpg"),
        (audio_whisper, "./audio/meeting.wav"),
    ]

    scheduler = Scheduler()
    current_sys_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"========== 当前系统时间：{current_sys_time} ==========\n")

    # ========== 串行执行并计时 ==========
    print("【1】开始串行执行所有任务")
    start_serial = datetime.now()
    scheduler.run_serial(task_queue)
    end_serial = datetime.now()
    serial_cost = (end_serial - start_serial).total_seconds()
    scheduler.report()

    # ========== 并发执行并计时 ==========
    print("\n【2】开始多线程并发执行所有任务")
    start_concurrent = datetime.now()
    scheduler.run_concurrent(task_queue)
    end_concurrent = datetime.now()
    concurrent_cost = (end_concurrent - start_concurrent).total_seconds()
    scheduler.report()

    print("\n【加分拓展】线程池并发执行演示")
    pool_start = datetime.now()
    scheduler.run_thread_pool(task_queue)
    pool_end = datetime.now()
    pool_cost = (pool_end - pool_start).total_seconds()
    scheduler.report()

    print("\n" + "#" * 70)
    print("全局性能对比总报表")
    print("#" * 70)
    print(f"系统当前时间：{current_sys_time}")
    print(f"串行全局总耗时：{serial_cost:.2f} 秒")
    print(f"多线程并发总耗时：{concurrent_cost:.2f} 秒")
    print(f"线程池并发总耗时：{pool_cost:.2f} 秒")
    save_time = serial_cost - concurrent_cost
    print(f"并发相比串行节省时长：{save_time:.2f} 秒")
    speed_up = serial_cost / concurrent_cost
    print(f"并发加速比：{speed_up:.2f}")
    print("#" * 70)

    scheduler.save_report(serial_cost, concurrent_cost)


if __name__ == "__main__":
    main()