import os
import re
import time
import csv
import json
import random

import pandas as pd
import requests
from openpyxl import load_workbook

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0",
    "Referer": "https://www.bilibili.com",
    #没Cookie会直接似
    "Cookie": "buvid3=CEC59B68-4F49-ADC8-B7EF-429D24FE7A5F93148infoc; b_nut=1750233593; _uuid=8103F7FC3-F3E9-8A66-104510-B2510D396F4F894295infoc; header_theme_version=CLOSE; enable_web_push=DISABLE; enable_feed_channel=ENABLE; buvid4=243608D4-9DFD-8777-7DF4-F0DA940EC2F593884-025061815-GuKBBLtVymGkCTwEMSXWDg%3D%3D; DedeUserID=88069331; DedeUserID__ckMd5=f91c381b47e73bea; theme-tip-show=SHOWED; CURRENT_QUALITY=0; rpdid=|(u)YYkk~|YY0J'u~l~kk|k|~; theme-avatar-tip-show=SHOWED; fingerprint=b24f20b29e54c9006a811a7ce41c978c; buvid_fp_plain=undefined; buvid_fp=b24f20b29e54c9006a811a7ce41c978c; PVID=1; hit-dyn-v2=1; b_lsid=E2AA8472_199610B1D75; bsource=search_bing; bmg_af_switch=1; bmg_src_def_domain=i1.hdslb.com; bp_t_offset_88069331=1114250078635163648; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTg1MjkxNjcsImlhdCI6MTc1ODI2OTkwNywicGx0IjotMX0.o89_OsIDE9VjhbrxFyiKyIqljCIdvXEVGHMPGfG6zpg; bili_ticket_expires=1758529107; theme-switch-show=SHOWED; timeMachine=0; CURRENT_FNVAL=2000; SESSDATA=36640930%2C1773824081%2C387ab%2A91CjBuEZVI-7QWDSX_-xpvMrLxvO34MqSOIjXftMgYRnN1xmEfp-K5mtp07LCRTHS3PxkSVnpnNkREOFhUNXMxM2Z6a0dfS0VIUHpQanFjNzRHZVRmdlJpNndNMHBld0h2WGZ3TXJ6SlNPZmNUR2NJRGI3eFZabDl5bWdNY08tRUNCaVZOZG9KMzFRIIEC; bili_jct=033b4929649fa6268253a1b74e21faed; home_feed_column=4; browser_resolution=674-708; sid=hgxsn7ip"
}

def get_oid(bvid):
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()['data']['aid'],response.json()['data']['title']
    except Exception as e:
        print(f"获取oid失败：{e}")
        return None


def get_page_comments(oid, page=1):
    url = "https://api.bilibili.com/x/v2/reply"
    params = {
        "type": 1,
        "oid": oid,
        "pn": page,
        "ps": 20,
        "sort": 1
    }
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()

        if data['code'] == 0:  #返回成功
            comments_list = []
            for reply in data['data']['replies']:
                comment_info = {
                    'id': reply['rpid'],
                    'oid': reply['oid'],
                    'user_id': reply['mid'],
                    'user_name': reply['member']['uname'],
                    'message': clean_string(reply['content']['message']),
                    'like_count': reply['like'],
                    'reply_time': timestamp_to_str_time(reply['ctime']),
                    'rcount':reply['rcount']
                }
                comments_list.append(comment_info)
            return comments_list
        else:
            print(f"API返回错误: {data['message']}")
            return []
    except Exception as e:
        print(f"请求评论API出错: {e}")
        return []

def fetch_all_comments(oid, max_pages=5):
    all_comments = []
    page = 1
    while page <= max_pages:
        print(f"正在抓取第 {page} 页的评论...")
        one_page_comments = get_page_comments(oid, page)
        if not one_page_comments: # 如果当前页没有评论，认为已抓取完毕
            break
        all_comments.extend(one_page_comments)
        page += 1
        time.sleep(random.uniform(1, 3)) #延迟
    return all_comments



def save_to_csv(comments, filename):
    if not comments:
        print("没有数据可保存")
        return
    df = pd.DataFrame(comments)

    sheet_name = "Sheet1"
    try:
        book = load_workbook(filename)
        with pd.ExcelWriter(
                filename,
                engine='openpyxl',
                mode='a',  # 追加模式
                if_sheet_exists='overlay'  #覆盖原工作表内容
        ) as writer:
            # 定位最后一行（跳过标题）
            start_row = book[sheet_name].max_row

            # 写入数据（跳过列名）
            df.to_excel(
                writer,
                sheet_name=sheet_name,
                startrow=start_row,
                index=False,
                header=False
            )
    except FileNotFoundError:
        # 文件不存在时直接创建新文件
        df.to_excel(filename, sheet_name=sheet_name, index=False)

def clean_string(s):
    """移除ASCII控制字符（0-31）除了制表符、换行符和回车符"""
    if isinstance(s, str):
        return re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', '', s)
    return s

def timestamp_to_str_time(timestamp, format="%Y-%m-%d %H:%M:%S"):
    try:
        time_tuple = time.localtime(timestamp)
        return time.strftime(format, time_tuple)
    except (ValueError, OSError) as e:
        return f"转换失败: {e}"


def get_video_comments(keyword,bvid,max_pages=10):
    time.sleep(random.uniform(2, 4))
    #bvid = "BV1sNbKzLEWR"
    #获取oid
    oid,title = get_oid(bvid)
    filename = f"{keyword}/comments/b站_{keyword}_视频评论.xlsx"
    if oid is None:
        print("获取oid失败，程序退出")
        exit()

    #抓取
    all_comments = fetch_all_comments(oid, max_pages)

    #保存
    save_to_csv(all_comments,filename)

    print(f"评论抓取完成！共抓取 {len(all_comments)} 条评论。")