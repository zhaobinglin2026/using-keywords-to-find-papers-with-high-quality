# ============================================
# Google Scholar Literature Collector
# Focused HCI / HRI / Clinical Workflow Search
# Using Selenium
# Updated Version
# ============================================

import time
import random
import re
import os
import pandas as pd

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# ============================================
# 配置区域
# ============================================

# 每个关键词搜索页数
MAX_PAGES = 3

# 年份限制
MIN_YEAR = 2021

# 引用数限制
MIN_CITATIONS_STAGE1 = 50
MIN_CITATIONS_STAGE2 = 3

# 输出路径（自己改）
OUTPUT_FILE = r"D:\PHD\find\Projects\HCC\Apply_pre\scholar_results.csv"

# ============================================
# 第一阶段关键词（高价值 foundational）
# ============================================

FOUNDATIONAL_KEYWORDS = [

    'attention-aware interaction healthcare',

    'interruption management clinical workflows',

    'workflow interruptions operating room',

    'context-aware interaction systems',

    'context-aware interruptions HCI',

    'situated interaction healthcare',

]

# ============================================
# 第二阶段关键词（高相关 niche）
# ============================================

NICHE_KEYWORDS = [

    'communication timing human-robot interaction',

    'attention-aware robot communication',

    'context-adaptive robot communication',

    'workflow-sensitive interaction healthcare',

    'peripheral interaction healthcare',

]

# ============================================
# Chrome 设置
# ============================================

options = Options()

# 如果你想后台运行（不显示浏览器）
# 取消下面注释

# options.add_argument("--headless")

options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

# ============================================
# 提取年份
# ============================================

def extract_year(text):

    years = re.findall(r'20\d{2}|19\d{2}', text)

    if years:
        return int(years[0])

    return None

# ============================================
# 提取引用数
# ============================================

def extract_citations(text):

    match = re.search(r'Cited by (\d+)', text)

    if match:
        return int(match.group(1))

    return 0

# ============================================
# Scholar 搜索函数
# ============================================

def search_scholar(keyword, min_citations):

    results = []

    print("\n==============================")
    print(f"Searching: {keyword}")
    print("==============================")

    for page in range(MAX_PAGES):

        start = page * 10

        url = (
            f"https://scholar.google.com/scholar?"
            f"q={keyword.replace(' ', '+')}"
            f"&hl=en"
            f"&as_ylo={MIN_YEAR}"
            f"&start={start}"
        )

        driver.get(url)

        # 防止被 Google 封
        time.sleep(random.uniform(5, 10))

        papers = driver.find_elements(By.CLASS_NAME, "gs_ri")

        for paper in papers:

            try:

                # 标题
                title_element = paper.find_element(By.TAG_NAME, "h3")
                title = title_element.text

                # 链接
                link = ""

                try:
                    link = title_element.find_element(
                        By.TAG_NAME,
                        "a"
                    ).get_attribute("href")

                except:
                    pass

                # 作者信息
                meta = paper.find_element(
                    By.CLASS_NAME,
                    "gs_a"
                ).text

                # 年份
                year = extract_year(meta)

                # 摘要
                snippet = ""

                try:
                    snippet = paper.find_element(
                        By.CLASS_NAME,
                        "gs_rs"
                    ).text

                except:
                    pass

                # footer
                footer = paper.find_element(
                    By.CLASS_NAME,
                    "gs_fl"
                ).text

                # 引用
                citations = extract_citations(footer)

                # 筛选
                if year is None:
                    continue

                if year < MIN_YEAR:
                    continue

                if citations < min_citations:
                    continue

                # 保存
                results.append({

                    "keyword": keyword,
                    "title": title,
                    "year": year,
                    "citations": citations,
                    "authors_info": meta,
                    "abstract": snippet,
                    "link": link

                })

                print(f"[{citations}] {title}")

            except Exception as e:

                print("Error:", e)

    return results

# ============================================
# 主程序
# ============================================

all_results = []

# ============================================
# Stage 1
# ============================================

print("\n########################################")
print("STAGE 1: FOUNDATIONAL PAPERS")
print("########################################")

for kw in FOUNDATIONAL_KEYWORDS:

    res = search_scholar(
        kw,
        MIN_CITATIONS_STAGE1
    )

    all_results.extend(res)

# ============================================
# Stage 2
# ============================================

print("\n########################################")
print("STAGE 2: NICHE PAPERS")
print("########################################")

for kw in NICHE_KEYWORDS:

    res = search_scholar(
        kw,
        MIN_CITATIONS_STAGE2
    )

    all_results.extend(res)

# ============================================
# DataFrame
# ============================================

df = pd.DataFrame(all_results)

# ============================================
# 检查结果
# ============================================

if len(df) > 0:

    # 去重
    df = df.drop_duplicates(subset=["title"])

    # 排序
    df = df.sort_values(
        by="citations",
        ascending=False
    )

    # 当前工作目录
    print("\nCurrent Working Directory:")
    print(os.getcwd())

    # 保存 CSV
    df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n===================================")
    print("DONE!")
    print(f"Saved to: {OUTPUT_FILE}")
    print("===================================")

else:

    print("\n===================================")
    print("No papers found.")
    print("===================================")

# ============================================
# 关闭浏览器
# ============================================

driver.quit()