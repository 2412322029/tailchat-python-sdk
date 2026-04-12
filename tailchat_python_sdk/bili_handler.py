import os

from bilibili_api import Credential, search, user, video
from bilibili_api.video import VideoDownloadURLDataDetecter
from dotenv import load_dotenv

from tailchat_python_sdk.handler import CommandHelper

load_dotenv()
SESSDATA = os.getenv("SESSDATA")
credits = Credential(SESSDATA)


def proxyimg(url: str):
    return f"[img]/bot/callback?url={url}[/img]"


async def search_video(keyword: str, page=1):
    results = await search.search(keyword=keyword, page=page)
    if not results:
        return "未找到搜索结果"

    # 查找视频结果
    video_results = None
    for item in results.get("result", []):
        if item.get("result_type") == "video":
            video_results = item.get("data", [])
            break

    if not video_results:
        return "未找到视频结果"

    # 构建BBcode
    bbcode = f"[b]搜索结果: {keyword} (第{page}页)[/b]\n\n"

    # 最多显示5个结果
    for i, vi in enumerate(video_results[:5], 1):
        title = vi.get("title", "未知标题")
        author = vi.get("author", "未知作者")
        play = vi.get("play", 0)
        duration = vi.get("duration", "0:00")
        pic = vi.get("pic", "")
        bvid = vi.get("bvid", "")

        bbcode += f"[b]{i}. {title}[/b]\n"
        bbcode += f"作者: {author}\n"
        bbcode += f"播放: {play:,} | 时长: {duration}\n"
        bbcode += "[box=info]" + f"{proxyimg(pic)}\n" if pic else "" + "[/box]"
        bbcode += f"链接: [url=https://www.bilibili.com/video/{bvid}]{bvid}[/url]\n"
        bbcode += "\n"

    return bbcode


async def video_info(bvid: str):
    v = video.Video(bvid=bvid, credential=credits)
    try:
        video_info = await v.get_info()
        if not video_info:
            return "未找到视频信息"

        # 获取视频基本信息
        title = video_info.get("title", "未知标题")
        author = video_info.get("owner", {}).get("name", "未知作者")
        play = video_info.get("stat", {}).get("view", 0)
        danmaku = video_info.get("stat", {}).get("danmaku", 0)
        like = video_info.get("stat", {}).get("like", 0)
        favorite = video_info.get("stat", {}).get("favorite", 0)
        duration = video_info.get("duration", 0)
        cover = video_info.get("pic", "")
        desc = video_info.get("desc", "无简介")

        # 格式化时长
        minutes, seconds = divmod(duration, 60)
        hours, minutes = divmod(minutes, 60)
        duration_str = (
            f"{hours}:{minutes:02d}:{seconds:02d}"
            if hours > 0
            else f"{minutes}:{seconds:02d}"
        )

        # 尝试获取音频链接
        audio_url = ""
        try:
            download_url = await v.get_download_url(page_index=0, html5=True)
            detecter = VideoDownloadURLDataDetecter(download_url)
            streams = detecter.detect_best_streams()
            if len(streams) > 1:
                audio_url = streams[1].url
        except Exception as e:
            print(f"获取音频链接失败: {e}")

        # 构建BBcode
        bbcode = f"[b]{title}[/b]\n"
        bbcode += f"BV号: {bvid}\n"
        bbcode += f"作者: {author}\n"
        bbcode += f"数据: 播放 {play:,} | 弹幕 {danmaku:,} | 点赞 {like:,} | 收藏 {favorite:,}\n"
        bbcode += f"时长: {duration_str}\n"
        bbcode += f"{proxyimg(cover)}\n" if cover else ""
        bbcode += f"[b]简介:[/b] {desc}\n" if desc else ""
        bbcode += f"链接: [url=https://www.bilibili.com/video/{bvid}]{bvid}[/url]\n"
        bbcode += f"https://www.bilibili.com/video/{bvid}\n"
        if audio_url:
            bbcode += f"[url={audio_url}]音频下载[/url]\n"

        return bbcode
    except Exception as e:
        return f"获取视频信息失败: {str(e)}"


async def getuser_info(uid: str, pn=1):
    data = await user.User(uid, credential=credits).get_subscribed_bangumi(ps=1, pn=pn)
    if not data:
        return "未找到订阅的番剧"
    bangumi = data.get("list", [])[0]
    if not bangumi:
        return "未找到订阅的番剧"
    title = bangumi.get("title", "未知标题")
    cover = bangumi.get("cover", "")
    evaluate = bangumi.get("evaluate", "无简介")
    rating = bangumi.get("rating", {})
    score = rating.get("score", "暂无评分")
    stat = bangumi.get("stat", {})
    view = stat.get("view", 0)
    danmaku = stat.get("danmaku", 0)
    follow = stat.get("follow", 0)
    styles = bangumi.get("styles", [])
    new_ep = bangumi.get("new_ep", {})
    index_show = new_ep.get("index_show", "未知更新状态")
    series = bangumi.get("series", {})
    series_title = series.get("title", title)
    short_url = bangumi.get("short_url", "")

    # 构建BBcode
    bbcode = f"[b]{series_title}[/b]\n"
    bbcode += f"{proxyimg(cover)}\n" if cover else ""
    bbcode += f"[b]评分:[/b] {score}\n"
    bbcode += f"[b]简介:[/b] {evaluate}\n"
    bbcode += f"[b]标签:[/b] {', '.join(styles)}\n" if styles else ""
    bbcode += f"[b]状态:[/b] {index_show}\n"
    bbcode += f"[b]数据:[/b] 观看 {view:,} | 弹幕 {danmaku:,} | 追番 {follow:,}\n"
    bbcode += f"[b]链接:[/b] {short_url}\n" if short_url else ""

    return bbcode


class MyCommandHelper(CommandHelper):
    def __init__(self):
        super().__init__()
        self.register(
            "biliinfo",
            self._getuser_info,
            "获取用户订阅的一个番剧信息 例如：/biliinfo <用户UID> <页码>",
        )
        self.register(
            "bilisearch",
            self._search_video,
            "搜索B站视频 例如：/bilisearch <关键词> <页码>",
        )
        self.register(
            "bilivideo", self._video_info, "获取B站视频信息 例如：/bilivideo <BV号>"
        )

    async def _getuser_info(self, args):
        if len(args) != 2:
            return "请输入正确的参数格式"
        uid = args[0]
        pn = int(args[1])
        if not uid:
            return "请输入用户UID"
        if pn <= 0:
            return "请输入正确的页码（1开始）"
        return await getuser_info(uid, pn)

    async def _search_video(self, args):
        if len(args) < 1:
            return "请输入搜索关键词"
        keyword = " ".join(args[:-1]) if len(args) > 1 else args[0]
        page = int(args[-1]) if len(args) > 1 and args[-1].isdigit() else 1
        if page <= 0:
            return "请输入正确的页码（1开始）"
        return await search_video(keyword, page)

    async def _video_info(self, args):
        if len(args) != 1:
            return "请输入正确的参数格式"
        bvid = args[0]
        if not bvid:
            return "请输入BV号"
        return await video_info(bvid)
