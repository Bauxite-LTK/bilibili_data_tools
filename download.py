import time
import random
import requests

bvid = "BV1CT411V72G"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0",
    "Referer": "https://www.bilibili.com",
    #没Cookie会直接似
    "Cookie": ""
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

