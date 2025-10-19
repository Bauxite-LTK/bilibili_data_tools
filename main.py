import os
import re
import requests
import json
import time
import random
import pandas as pd
import openpyxl
from bs4 import BeautifulSoup
from urllib.parse import quote
import comments
from comments import get_video_comments

#本程序会创建两个表：
#视频表: (
#       oid(主键),
#       bvid,
#       title,
#       description,
#       author_id(外键，虽然没做user表),
#       author_name(违反3NF，如果有user表，应该在user表里),
#       play_count,
#       danmaku_count,
#       duration,
#       upload_time,
#       link
#       )

#评论表: (
#       id(主键),
#       oid(外键),
#       user_id(外键，虽然没做user表),
#       user_name(违反3NF，如果有user表，应该在user表里),
#       message,
#       like_count,
#       reply_time,
#       rcount
#       )
#
#       如果要做user表会不会有点恐怖


headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0",
    "Referer": "https://www.bilibili.com",
    #没Cookie会直接似
    "Cookie": "buvid3=CEC59B68-4F49-ADC8-B7EF-429D24FE7A5F93148infoc; b_nut=1750233593; _uuid=8103F7FC3-F3E9-8A66-104510-B2510D396F4F894295infoc; header_theme_version=CLOSE; enable_web_push=DISABLE; enable_feed_channel=ENABLE; buvid4=243608D4-9DFD-8777-7DF4-F0DA940EC2F593884-025061815-GuKBBLtVymGkCTwEMSXWDg%3D%3D; DedeUserID=88069331; DedeUserID__ckMd5=f91c381b47e73bea; theme-tip-show=SHOWED; CURRENT_QUALITY=0; rpdid=|(u)YYkk~|YY0J'u~l~kk|k|~; theme-avatar-tip-show=SHOWED; fingerprint=b24f20b29e54c9006a811a7ce41c978c; buvid_fp_plain=undefined; buvid_fp=b24f20b29e54c9006a811a7ce41c978c; PVID=1; hit-dyn-v2=1; b_lsid=E2AA8472_199610B1D75; bsource=search_bing; bmg_af_switch=1; bmg_src_def_domain=i1.hdslb.com; bp_t_offset_88069331=1114250078635163648; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTg1MjkxNjcsImlhdCI6MTc1ODI2OTkwNywicGx0IjotMX0.o89_OsIDE9VjhbrxFyiKyIqljCIdvXEVGHMPGfG6zpg; bili_ticket_expires=1758529107; theme-switch-show=SHOWED; timeMachine=0; CURRENT_FNVAL=2000; SESSDATA=36640930%2C1773824081%2C387ab%2A91CjBuEZVI-7QWDSX_-xpvMrLxvO34MqSOIjXftMgYRnN1xmEfp-K5mtp07LCRTHS3PxkSVnpnNkREOFhUNXMxM2Z6a0dfS0VIUHpQanFjNzRHZVRmdlJpNndNMHBld0h2WGZ3TXJ6SlNPZmNUR2NJRGI3eFZabDl5bWdNY08tRUNCaVZOZG9KMzFRIIEC; bili_jct=033b4929649fa6268253a1b74e21faed; home_feed_column=4; browser_resolution=674-708; sid=hgxsn7ip"
}


def get_bilibili_search_results(keyword, page=1):
    encoded_keyword = quote(keyword)
    api_url = f"https://api.bilibili.com/x/web-interface/search/type?search_type=video&keyword={encoded_keyword}&page={page}"
    try:
        response = requests.get(api_url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None


def parse_search_results(keyword,data,getc_author_condition = r'.*',getc_play_condition = 20000):
    if not data or data.get("code") != 0:
        print("未获取到有效数据")
        return []

    results = []
    adv_results = []
    for item in data["data"]["result"]:
        #提取视频信息
        if item['type']!='video':continue
        oid,title = comments.get_oid(item['bvid'])
        video_info = {
            "oid": oid,
            "bvid": item['bvid'],
            "title": title,
            "discription": BeautifulSoup(item["description"], "html.parser").get_text(),
            "author_id": item["mid"],
            "author_name": item["author"],
            "play_count": item["play"],
            "danmaku_count": item["danmaku"],
            "duration": item["duration"],
            "upload_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(item["pubdate"])),
            "link": f"https://www.bilibili.com/video/{item['bvid']}"
        }
        results.append(video_info)
        if re.fullmatch(getc_author_condition, item["author"]) and item["play"]>=getc_play_condition:
            print(f"发现符合提取评论条件的视频! 作者: {item["author"]}")
            print(f"标题: {item["title"].replace('<em class="keyword">', '').replace('</em>', '')}")
            adv_results.append(video_info)
            get_video_comments(keyword,item['bvid'],3)

    return results,adv_results


def save_to_excel(data, filename):
    if not data:
        print("没有数据可保存")
        return

    df = pd.DataFrame(data)
    df.to_excel(filename, index=False)
    print(f"数据已保存到 {filename}")


def main():
    keyword = "四六级"
    max_page = 5
    all_results = []
    all_adv_results = []


    if os.path.exists(f"{keyword}/comments/b站_{keyword}_视频评论.xlsx"):
        os.remove(f"{keyword}/comments/b站_{keyword}_视频评论.xlsx")

    print(f"开始爬取B站关于'{keyword}'的视频...")
    if not os.path.exists(keyword):
        os.mkdir(keyword)
    if not os.path.exists(f"{keyword}/comments"):
        os.mkdir(f"{keyword}/comments")

    for page in range(1, max_page):
        print(f"正在爬取第 {page} 页的视频...")
        data = get_bilibili_search_results(keyword, page)

        if data:
            page_results,page_adv_results = parse_search_results(keyword,data)

            all_results.extend(page_results)
            all_adv_results.extend(page_adv_results)
            print(f"第 {page} 页爬取完成，获取到 {len(page_results)} 个视频")
            #print(f"另外发现了{len(page_adv_results)} 个五字神人的过万播放视频")
        else:
            print(f"第 {page} 页爬取失败")

        # 随机延迟，避免请求过快
        time.sleep(random.uniform(2, 5))

    print(f"\n共爬取到 {len(all_results)} 个视频")
    print(f"其中一共有{len(all_adv_results)} 个五字神人的过万播放视频")

    if all_results:
        # 保存结果到Excel
        filename = f"{keyword}/b站_{keyword}_搜索结果.xlsx"
        #adv_filename = f"{keyword}/b站_五字神人过万播放_{keyword}_搜索结果.xlsx"
        save_to_excel(all_results, filename)
        #save_to_excel(all_adv_results, adv_filename)

        # 打印前5个结果
        # print("\n前5个视频信息:")
        # for i, video in enumerate(all_results[:5], 1):
        #     print(f"\n视频 {i}:")
        #     print(f"标题: {video['标题']}")
        #     print(f"UP主: {video['UP主']}")
        #     print(f"简介: {video['简介'][:100]}...")
        #     print(f"播放量: {video['播放量']}")
        #     print(f"发布时间: {video['发布时间']}")
        #     print(f"链接: {video['视频链接']}")
    else:
        print("没有获取到视频信息")


if __name__ == "__main__":
    main()