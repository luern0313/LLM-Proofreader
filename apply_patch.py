import json
import os

# ================= 配置 =================
ORIGINAL_FILE = "script.txt"  # 原始文件
PROOFREAD_JSON = "correction_report.jsonl"  # 大模型生成的勘误表文件
OUTPUT_FILE = "script_fixed.txt"  # 输出的新文件
# =======================================


def apply_patch():
    print()
    if not os.path.exists(ORIGINAL_FILE):
        print(f"Error: 找不到原始文件 {ORIGINAL_FILE}")
        return
    if not os.path.exists(PROOFREAD_JSON):
        print(f"Error: 找不到勘误表文件 {PROOFREAD_JSON}")
        return

    print("正在读取文件...")

    with open(ORIGINAL_FILE, 'r', encoding='utf-8') as f:
        original_lines = f.readlines()

    corrections = {}
    with open(PROOFREAD_JSON, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line: continue
            try:
                data = json.loads(line)
                if 'line' in data:
                    corrections[data['line']] = data
            except json.JSONDecodeError:
                print(f"Warning: 勘误表第 {line_num} 行格式错误，已跳过。")

    print(f"原始剧本共 {len(original_lines)} 行。")
    print(f"加载了 {len(corrections)} 处修改建议。")
    print("-" * 30)

    replaced_count = 0
    mismatch_count = 0

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f_out:
        for line, original_line in enumerate(original_lines):

            if line in corrections:
                item = corrections[line]
                corrected_text = item['corrected']
                recorded_original = item['original']

                if original_line.strip() != recorded_original.strip():
                    print(f"Warning: 行号 {line} 内容不匹配，未执行替换！")
                    print(f"  文件原文: {original_line.strip()}")
                    print(f"  JSON原文: {recorded_original.strip()}")
                    mismatch_count += 1
                    f_out.write(original_line)
                else:
                    f_out.write(corrected_text + "\n")
                    replaced_count += 1
            else:
                f_out.write(original_line)

    print("-" * 30)
    print(f"处理完成！新文件已保存为: {OUTPUT_FILE}")
    print(f"成功替换: {replaced_count} 行")
    if mismatch_count > 0:
        print(f"Warning: 跳过替换: {mismatch_count} 行 (由于原文内容不匹配)")
    else:
        print("所有修改均已完美匹配并应用。")


if __name__ == "__main__":
    apply_patch()
