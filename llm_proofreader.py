import os
import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI
from tqdm import tqdm

# =================== 配置 ===================
API_KEY = "apikey"
BASE_URL = "https://api.deepseek.com"

INPUT_FILE = "script.txt"
OUTPUT_REPORT = "correction_report.jsonl"
LINES_PER_BATCH = 10  # 单次处理行数
MAX_WORKERS = 15  # 并发数量
MAX_RETRIES = 5  # 单个批次失败最大重试次数
# ===========================================


client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
write_lock = threading.Lock()


def get_proofread_prompt(batch_data):
    formatted_text = "\n".join([f"<{pid}>{text}" for pid, text in batch_data])

    # 确切中文错别字
    # 确切中文错别字和语法错误
    # 确切中文错别字、语法错误以及需要润色
    return [
        {"role": "system", "content": """你是一个专业的文本校对工具。你的任务是输出一个 JSON 对象，包含检测到**确切中文错别字**的行。

### 严格遵守处理规则：
1. **不返回无错误的行**：如果一行文本不需要修改，**绝对不要**把它包含在返回的列表中。
2. **不要润色**：不要进行文学润色、风格调整。
3. **理解原文**：阅读并理解原文，不修改原文中可能有意出现的谐音梗、为避嫌故意更换的字等情况。
4. **有效修改**：返回项中的 "corrected" 必须与 "original" 不同。
5. **格式要求**：你必须返回包含key为 "corrections" 的 JSON 对象。
   例如：{"corrections": [{"line": 102, "original": "原文", "corrected": "修正文", "reason": "原因"}]}

### 文本中不属于错误的情况：

### 示例：
输入：
<101>今天天气真好啊。
<102>他打开了房间地门。
<103>虽然有写危险，但他还是去了。

输出（注意line 101被忽略了，因为不需要修改）：
{"corrections": [
    {"line": 102, "original": "他打开了房间地门。", "corrected": "他打开了房间的门。", "reason": "'地'应为'的'"},
    {"line": 103, "original": "虽然有写危险，但他还是去了。", "corrected": "虽然有些危险，但他还是去了。", "reason": "'有写'应为'有些'"}
]}"""},
        {"role": "user", "content": f"请处理以下文本片段（如果无错误则 corrections 返回空列表[]）：\n\n{formatted_text}"}
    ]


def process_batch(batch_lines, start_index, pbar):
    """
    处理单个批次的函数
    :param batch_lines: 当前批次的文本行列表
    :param start_index: 当前批次的起始行号
    :param pbar: 进度条对象
    """
    # 构建带行号的数据
    batch_data = [(start_index + idx, text) for idx, text in enumerate(batch_lines) if text.strip()]
    if not batch_data:
        pbar.update(1)
        return

    messages = get_proofread_prompt(batch_data)

    # 重试逻辑
    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.1
            )

            content = response.choices[0].message.content

            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                print()
                print(f"Error: [Batch {start_index}] JSON 解析失败，跳过")
                break

            corrections = data.get("corrections", [])
            if isinstance(data, list):
                corrections = data

            if corrections:
                buffer = []
                for item in corrections:
                    # 再次校验是否有实际修改
                    if item.get('original', '').strip() == item.get('corrected', '').strip():
                        continue
                    buffer.append(json.dumps(item, ensure_ascii=False))

                if buffer:
                    with write_lock:
                        with open(OUTPUT_REPORT, 'a', encoding='utf-8') as f_out:
                            f_out.write("\n".join(buffer) + "\n")

            break

        except Exception as e:
            # 指数退避
            if attempt < MAX_RETRIES - 1:
                time.sleep(2 * (attempt + 1))
            else:
                print()
                print(f"Error: [Batch {start_index}] 处理失败，达到最大重试次数: {e}")

    pbar.update(1)


def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: 文件 {INPUT_FILE} 不存在")
        return

    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f.readlines()]

    total_lines = len(lines)
    num_batches = (total_lines + LINES_PER_BATCH - 1) // LINES_PER_BATCH

    print()
    print(f"共 {total_lines} 行，分为 {num_batches} 个批次处理。")
    print(f"并发数: {MAX_WORKERS}")

    futures_tasks = []

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        with tqdm(total=num_batches, desc="校对进度", unit="batch") as pbar:
            for i in range(0, total_lines, LINES_PER_BATCH):
                batch = lines[i: i + LINES_PER_BATCH]
                future = executor.submit(process_batch, batch, i, pbar)
                futures_tasks.append(future)

            for future in as_completed(futures_tasks):
                try:
                    future.result()
                except Exception as e:
                    print(f"Error: 线程执行错误 {e}")

    print()
    print(f"校对完成！结果已保存至 {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()