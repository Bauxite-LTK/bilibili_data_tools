import time
import random
import requests

bvid = "BV1CT411V72G"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0",
    "Referer": "https://www.bilibili.com",
    #没Cookie会直接似
    "Cookie": "buvid3=CEC59B68-4F49-ADC8-B7EF-429D24FE7A5F93148infoc; b_nut=1750233593; _uuid=8103F7FC3-F3E9-8A66-104510-B2510D396F4F894295infoc; header_theme_version=CLOSE; enable_web_push=DISABLE; enable_feed_channel=ENABLE; buvid4=243608D4-9DFD-8777-7DF4-F0DA940EC2F593884-025061815-GuKBBLtVymGkCTwEMSXWDg%3D%3D; DedeUserID=88069331; DedeUserID__ckMd5=f91c381b47e73bea; theme-tip-show=SHOWED; CURRENT_QUALITY=0; rpdid=|(u)YYkk~|YY0J'u~l~kk|k|~; theme-avatar-tip-show=SHOWED; fingerprint=b24f20b29e54c9006a811a7ce41c978c; buvid_fp_plain=undefined; buvid_fp=b24f20b29e54c9006a811a7ce41c978c; PVID=1; hit-dyn-v2=1; b_lsid=E2AA8472_199610B1D75; bsource=search_bing; bmg_af_switch=1; bmg_src_def_domain=i1.hdslb.com; bp_t_offset_88069331=1114250078635163648; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTg1MjkxNjcsImlhdCI6MTc1ODI2OTkwNywicGx0IjotMX0.o89_OsIDE9VjhbrxFyiKyIqljCIdvXEVGHMPGfG6zpg; bili_ticket_expires=1758529107; theme-switch-show=SHOWED; timeMachine=0; CURRENT_FNVAL=2000; SESSDATA=36640930%2C1773824081%2C387ab%2A91CjBuEZVI-7QWDSX_-xpvMrLxvO34MqSOIjXftMgYRnN1xmEfp-K5mtp07LCRTHS3PxkSVnpnNkREOFhUNXMxM2Z6a0dfS0VIUHpQanFjNzRHZVRmdlJpNndNMHBld0h2WGZ3TXJ6SlNPZmNUR2NJRGI3eFZabDl5bWdNY08tRUNCaVZOZG9KMzFRIIEC; bili_jct=033b4929649fa6268253a1b74e21faed; home_feed_column=4; browser_resolution=674-708; sid=hgxsn7ip"
}
def get_pages(bvid):
    url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()['data']['pages']
    except Exception as e:
        print(f"获取oid失败：{e}")
        return None


def get_video_pages_url720(bvid):
    pages = get_pages(bvid)
    page_list= []
    for page in pages:
        cid = page['cid']
        url = "https://api.bilibili.com/x/player/wbi/playurl"
        params = {
            "bvid": bvid,
            "cid":cid,
            "qn":32,
            "fnval":1
        }

        try:
            response = requests.get(url, headers=headers, params=params, timeout = 10)
            response.raise_for_status()
            data = response.json()['data']
            if response.json()['code']==0:
                #获取指定分P的下载url
                durl = data['durl'][0]['url']
                print(f"成功获取到{bvid}视频{page['page']}P的url")
                page_info={
                    "bvid": bvid,
                    "cid": cid,
                    "page_num": page['page'],
                    "part_title": page['part'],
                    "url": data['durl'][0]['url']
                }
                page_list.append(page_info)
                time.sleep(random.uniform(1, 3))
        except Exception as e:
            print(f"获取{bvid}视频url失败,{e}")
            return None
    return page_list


def download_page(page):
    filename = f"{bvid}_{page['page_num']}P.mp4"
    print(f"准备下载: 视频bv号: {page['bvid']},分P标题: {page['part_title']}")
    try:
        # 发送 GET 请求
        response = requests.get(page['url'], headers=headers, stream=True)
        response.raise_for_status()  # 检查请求是否成功
        print("开始下载...")

        # 写入文件
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=16384):
                f.write(chunk)

        print(f"下载成功! 文件已保存至: {filename}")
    except Exception as e:
        print(f"下载失败: {str(e)}")


def download_video(bvid):
    pages = get_video_pages_url720(bvid)
    for page in pages:
        download_page(page)



if __name__ == "__main__":
    download_video(bvid)

