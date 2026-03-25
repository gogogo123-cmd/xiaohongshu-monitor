#!/usr/bin/env python3
"""
小红书热点监控爬虫脚本
按预设关键词抓取小红书搜索结果，解析笔记数据并存入 data.json
"""

import json
import os
import random
import time
from datetime import datetime, timedelta

import requests
from bs4 import BeautifulSoup

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(SCRIPT_DIR, "data.json")

# 18-23岁女性高频话题关键词（小红书）
KEYWORDS = [
    "穿搭", "美妆", "护肤", "小说推荐", "追剧", "二次元",
    "恋爱", "校园", "减肥", "自律", "拍照", "发型",
    "平价好物", "学生党", "闺蜜", "旅行", "美食", "手账",
    "女性向游戏", "乙游", "文游",
]

# 抖音热门关键词
DOUYIN_KEYWORDS = [
    "舞蹈挑战", "变装", "情感语录", "美食探店", "搞笑段子",
    "剧情演绎", "颜值", "健身打卡", "生活记录", "才艺展示",
    "穿搭分享", "旅游攻略", "萌宠日常", "手工DIY", "知识分享",
]

# 快手热门关键词
KUAISHOU_KEYWORDS = [
    "农村生活", "才艺展示", "直播切片", "实用技巧", "手工制作",
    "乡村美食", "搞笑日常", "正能量", "户外赶海", "家常菜",
    "育儿分享", "汽车改装", "钓鱼", "广场舞", "小生意",
]

# B站热门关键词
BILIBILI_KEYWORDS = [
    "二次元", "鬼畜", "知识区", "游戏实况", "动漫混剪",
    "科技数码", "美食制作", "影视解说", "音乐翻唱", "手绘教程",
    "大学生活", "编程教学", "历史科普", "开箱测评", "虚拟主播",
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def scrape_keyword(keyword, session):
    """抓取某个关键词的搜索结果"""
    url = "https://www.xiaohongshu.com/search_result"
    params = {"keyword": keyword, "source": "web_search_result_notes"}
    notes = []
    try:
        resp = session.get(url, params=params, headers=HEADERS, timeout=10)
        if resp.status_code != 200:
            print(f"  [!] 请求失败 status={resp.status_code}")
            return notes
        soup = BeautifulSoup(resp.text, "html.parser")
        # 小红书搜索页使用动态渲染，静态HTML中可提取的数据有限
        # 尝试解析笔记卡片
        cards = soup.select("section.note-item, div.note-item, a.cover")
        for card in cards[:20]:
            title_el = card.select_one(".title, .note-title, .desc")
            title = title_el.get_text(strip=True) if title_el else ""
            if not title:
                continue
            notes.append({
                "title": title,
                "keyword": keyword,
                "likes": 0,
                "collects": 0,
                "comments": 0,
                "type": "图文",
                "tags": [keyword],
                "timestamp": datetime.now().isoformat(),
            })
    except Exception as e:
        print(f"  [!] 抓取异常: {e}")
    return notes


def generate_demo_data():
    """生成模拟数据用于看板演示（当爬虫受限时使用）"""
    print("[*] 生成模拟演示数据...")
    notes = []
    now = datetime.now()
    content_types = ["图文", "视频"]
    title_templates = {
        "穿搭": [
            "春季必入的{}件单品，学生党友好！",
            "小个子女生穿搭公式，显高{}cm不是梦",
            "这件{}也太好看了吧！姐妹们冲",
            "一周穿搭分享｜{}风格拿捏",
            "平价穿搭合集｜全身不超过{}元",
        ],
        "美妆": [
            "新手化妆教程｜{}分钟出门妆容",
            "这个{}色号绝了！黄皮救星",
            "平价{}替代大牌，学生党必看",
            "素颜感妆容教程，{}步搞定",
            "今年最火的{}个腮红色推荐",
        ],
        "护肤": [
            "烂脸急救！{}天修复屏障",
            "学生党护肤好物｜均价不超{}元",
            "油皮亲妈！这个{}真的绝",
            "换季护肤攻略，{}个tips记住",
            "早C晚A{}周使用报告",
        ],
        "小说推荐": [
            "熬夜追完的{}本小说，太上头了",
            "高质量{}文推荐，每本都是神作",
            "这本{}小说看了{}遍还想看",
            "言情小说推荐｜{}类型合集",
            "冷门但好看的{}本小说",
        ],
        "追剧": [
            "最近超火的{}部剧，姐妹快追！",
            "熬夜追完了！这部{}太好哭了",
            "{}集一口气看完，根本停不下来",
            "韩剧推荐｜{}类型的天花板",
            "国产剧终于出了部能打的{}",
        ],
        "二次元": [
            "cos｜{}角色妆面教程",
            "这个{}手办也太精致了吧！",
            "二次元穿搭｜日常也能穿的{}风",
            "漫展必备｜{}道具制作教程",
            "安利这部{}番，看了就回不去了",
        ],
        "恋爱": [
            "和男友的{}个甜蜜日常",
            "恋爱{}个月纪念日vlog",
            "单身女孩如何提升魅力？{}个小技巧",
            "异地恋{}天，我们是这样维持的",
            "约会穿搭分享｜{}场景全覆盖",
        ],
        "校园": [
            "大学生必看！{}个实用技能",
            "宿舍好物分享｜{}件提升幸福感",
            "大学{}年，我后悔没早点知道这些",
            "期末复习攻略｜{}天冲刺计划",
            "校园拍照地点分享｜{}个绝美机位",
        ],
        "减肥": [
            "{}天瘦{}斤！真实记录",
            "帕梅拉跟练{}周，变化太明显了",
            "减脂餐分享｜好吃不胖的{}道菜",
            "小基数减肥｜{}个月体态变化",
            "腰腹训练{}分钟，马甲线安排上",
        ],
        "自律": [
            "5点起床的第{}天，变化太大了",
            "自律打卡｜{}个月养成好习惯",
            "高效学习法｜每天{}小时就够了",
            "早起vlog｜我的{}点晨间routine",
            "自律清单｜每天必做的{}件事",
        ],
        "拍照": [
            "拍照姿势合集｜{}个万能pose",
            "手机拍照技巧｜{}秒出大片",
            "氛围感拍照教程｜{}风格分享",
            "闺蜜拍照姿势｜{}组超出片",
            "自拍技巧｜{}个角度最显脸小",
        ],
        "发型": [
            "今年最火的{}款发型，显脸小！",
            "自己在家做{}造型，超简单",
            "方脸适合的{}款发型推荐",
            "编发教程｜{}分钟搞定",
            "染发色卡｜{}个显白色推荐",
        ],
        "平价好物": [
            "月薪{}也能拥有的品质生活",
            "淘宝{}元以下好物合集",
            "学生党必入的{}件平价好物",
            "{}元平替合集，省钱又好用",
            "宿舍好物｜{}件提升幸福感",
        ],
        "学生党": [
            "学生党必备app推荐｜{}个超实用",
            "大学生省钱攻略｜月均{}元",
            "学生党兼职推荐｜{}种靠谱方式",
            "宿舍收纳神器｜{}件整理好物",
            "学生党护肤品推荐｜均价{}元",
        ],
        "闺蜜": [
            "闺蜜旅行vlog｜{}日游攻略",
            "闺蜜拍照合集｜{}个创意pose",
            "和闺蜜的日常｜{}个搞笑瞬间",
            "闺蜜穿搭联动｜{}风格配对",
            "送闺蜜礼物推荐｜{}元预算",
        ],
        "旅行": [
            "{}天{}夜旅行攻略，人均{}元",
            "小众旅行地推荐｜{}个绝美目的地",
            "旅行穿搭合集｜{}套look分享",
            "学生党旅行｜{}元玩转周末",
            "拍照超出片的{}个景点推荐",
        ],
        "美食": [
            "宿舍美食｜{}分钟搞定的懒人餐",
            "网红美食测评｜这家{}真的绝",
            "自制饮品｜在家做{}杯奶茶",
            "减脂美食｜好吃不胖的{}道菜",
            "校园周边美食地图｜{}家必吃店",
        ],
        "手账": [
            "手账排版灵感｜{}种风格分享",
            "手账素材分享｜{}个免费资源",
            "新手手账教程｜{}步入门指南",
            "手账工具推荐｜{}件必备好物",
            "每月手账复盘｜{}月总结",
        ],
        "女性向游戏": [
            "女性向游戏推荐｜{}款高颜值男主",
            "这款女性向手游也太好哭了吧！第{}章泪崩",
            "女性向游戏入坑指南｜{}款新手必玩",
            "盘点女性向游戏{}大名场面，心动值拉满",
            "氪金{}元的女性向游戏体验报告",
        ],
        "乙游": [
            "乙游推荐｜{}款让我心动的男主",
            "这个乙游卡面也太绝了吧！{}连抽记录",
            "乙游新手攻略｜{}天速通主线",
            "盘点乙游{}大刀片名场面，哭了",
            "乙游男主颜值排行｜我心中的TOP{}",
        ],
        "文游": [
            "文游推荐｜{}款剧情封神的宝藏游戏",
            "这款文游剧情也太绝了！通关{}小时感受",
            "冷门文游安利｜{}款小众但好玩",
            "文游入坑指南｜新手必玩的{}款",
            "文游剧情排行｜我心中的TOP{}",
        ],
    }

    for keyword in KEYWORDS:
        templates = title_templates.get(keyword, [
            f"{keyword}分享｜超实用的{{}}个技巧",
            f"关于{keyword}，你一定要知道的{{}}件事",
            f"{keyword}合集｜{{}}个宝藏推荐",
            f"我的{keyword}心得｜坚持{{}}天的变化",
            f"{keyword}入门指南｜{{}}步快速上手",
        ])
        num_notes = random.randint(15, 30)
        for _ in range(num_notes):
            template = random.choice(templates)
            nums = [random.randint(1, 30) for _ in range(template.count("{}"))]
            title = template.format(*nums) if nums else template
            is_hot = random.random() < 0.15
            if is_hot:
                likes = random.randint(5000, 50000)
                collects = random.randint(2000, 20000)
                comments = random.randint(500, 5000)
            else:
                likes = random.randint(100, 8000)
                collects = random.randint(50, 3000)
                comments = random.randint(10, 800)
            content_type = random.choices(content_types, weights=[0.45, 0.55])[0]
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            ts = now - timedelta(days=days_ago, hours=hours_ago)
            extra_tags = random.sample(
                [k for k in KEYWORDS if k != keyword],
                k=random.randint(0, 3),
            )
            notes.append({
                "title": title,
                "keyword": keyword,
                "likes": likes,
                "collects": collects,
                "comments": comments,
                "type": content_type,
                "tags": [keyword] + extra_tags,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "platform": "xiaohongshu",
            })
    random.shuffle(notes)
    return notes


def generate_douyin_data():
    """生成抖音模拟数据"""
    print("[*] 生成抖音模拟数据...")
    notes = []
    now = datetime.now()
    content_types = ["视频", "图文"]
    title_templates = {
        "舞蹈挑战": [
            "全网最火舞蹈挑战！{}秒学会",
            "这个舞蹈太上头了！已经跳了{}遍",
            "挑战{}天学会最难舞蹈",
            "闺蜜舞蹈挑战｜默契度{}%",
            "跳了{}遍终于学会了这个舞",
        ],
        "变装": [
            "{}秒变装挑战，看到最后惊艳了",
            "从路人到女神只需要{}秒",
            "闺蜜变装PK｜第{}次挑战",
            "古装变装｜梦回{}朝",
            "制服变装合集｜{}套造型",
        ],
        "情感语录": [
            "看完这{}句话，突然就释怀了",
            "成年人的崩溃就在一瞬间｜第{}天",
            "这{}句话治愈了我的emo",
            "凌晨{}点看到这段话破防了",
            "{}个让人落泪的瞬间",
        ],
        "美食探店": [
            "人均{}元吃到撑！这家店太良心了",
            "排队{}小时才吃到的网红店，值了！",
            "这条街{}家美食全测评",
            "隐藏在巷子里的{}年老店",
            "{}元吃遍整条美食街",
        ],
        "搞笑段子": [
            "笑了{}遍还想笑的沙雕日常",
            "和朋友的{}个搞笑瞬间",
            "第{}次看还是忍不住笑",
            "这个段子我转发了{}次",
            "今日份快乐｜{}个搞笑片段",
        ],
        "剧情演绎": [
            "反转来了！看了{}遍才懂",
            "这个剧情也太绝了｜第{}集",
            "演技炸裂！{}秒入戏",
            "连续剧情第{}集｜结局意想不到",
            "一人分饰{}角，你认出来几个",
        ],
        "颜值": [
            "素颜和化妆的差距有多大｜第{}天",
            "这是什么神仙颜值！{}万人点赞",
            "氛围感美女的{}个特征",
            "颜值打分挑战｜{}分你给多少",
            "这组照片花了{}分钟拍的",
        ],
        "健身打卡": [
            "健身第{}天｜身材变化太明显了",
            "{}分钟暴汗训练，在家就能做",
            "从{}斤到马甲线，我用了多久",
            "跟练{}周，体态变化记录",
            "腹肌养成第{}天打卡",
        ],
        "生活记录": [
            "独居女孩的一天｜第{}天vlog",
            "下班后的{}小时怎么过",
            "搬家后的第{}天，终于收拾好了",
            "月薪{}的生活是什么样的",
            "一个人的周末｜{}件小确幸",
        ],
        "才艺展示": [
            "自学钢琴第{}天，进步太大了",
            "{}秒手速挑战，你能跟上吗",
            "画了{}个小时的作品，值了",
            "这个技能学了{}年才练成",
            "街头表演引来{}人围观",
        ],
        "穿搭分享": [
            "这件{}元的衣服也太好看了",
            "一周穿搭不重样｜{}套look",
            "微胖女孩穿搭｜显瘦{}斤",
            "{}元搞定全身穿搭",
            "今年最火的{}款单品",
        ],
        "旅游攻略": [
            "去{}玩人均只要{}元",
            "这个景点{}%的人不知道",
            "{}天{}夜旅游攻略，收藏不亏",
            "最美自驾线路｜全程{}公里",
            "小众旅行地｜{}个绝美打卡点",
        ],
        "萌宠日常": [
            "猫咪的{}个迷惑行为",
            "养了{}天的小猫终于粘人了",
            "狗子的搞笑日常｜第{}天",
            "这只猫也太可爱了吧！{}万赞",
            "宠物的{}个暖心瞬间",
        ],
        "手工DIY": [
            "花{}元自己做了一个，比买的好看",
            "手工达人教你{}分钟做出来",
            "这个手工也太治愈了｜第{}个作品",
            "旧物改造｜{}元变废为宝",
            "超简单手工教程｜{}步搞定",
        ],
        "知识分享": [
            "{}个冷知识，第一个就惊了",
            "学会这{}招，工资涨了一倍",
            "看完这{}分钟，胜读十年书",
            "{}%的人都不知道的生活技巧",
            "每天学点新知识｜第{}天",
        ],
    }
    for keyword in DOUYIN_KEYWORDS:
        templates = title_templates.get(keyword, [
            f"{keyword}分享｜{{}}个精彩片段",
            f"关于{keyword}，这{{}}个太绝了",
            f"{keyword}合集｜第{{}}期",
            f"我的{keyword}日常｜第{{}}天",
            f"{keyword}教程｜{{}}分钟学会",
        ])
        num_notes = random.randint(15, 30)
        for _ in range(num_notes):
            template = random.choice(templates)
            nums = [random.randint(1, 30) for _ in range(template.count("{}"))]
            title = template.format(*nums) if nums else template
            is_hot = random.random() < 0.15
            if is_hot:
                likes = random.randint(10000, 100000)
                collects = random.randint(3000, 30000)
                comments = random.randint(1000, 10000)
            else:
                likes = random.randint(200, 15000)
                collects = random.randint(50, 5000)
                comments = random.randint(20, 1500)
            content_type = random.choices(content_types, weights=[0.85, 0.15])[0]
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            ts = now - timedelta(days=days_ago, hours=hours_ago)
            extra_tags = random.sample(
                [k for k in DOUYIN_KEYWORDS if k != keyword],
                k=random.randint(0, 3),
            )
            notes.append({
                "title": title,
                "keyword": keyword,
                "likes": likes,
                "collects": collects,
                "comments": comments,
                "type": content_type,
                "tags": [keyword] + extra_tags,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "platform": "douyin",
            })
    random.shuffle(notes)
    return notes


def generate_kuaishou_data():
    """生成快手模拟数据"""
    print("[*] 生成快手模拟数据...")
    notes = []
    now = datetime.now()
    content_types = ["视频", "图文"]
    title_templates = {
        "农村生活": [
            "农村大姐的一天｜第{}天记录",
            "回村第{}天，这才是生活啊",
            "农村赶集买了{}样好东西",
            "乡下老家的{}个美好瞬间",
            "在农村生活{}天后不想回城了",
        ],
        "才艺展示": [
            "民间高手在线表演｜第{}个绝活",
            "大爷的{}秒神操作，全场惊呆",
            "自学{}天，终于成功了",
            "这个才艺学了{}年才练成",
            "街边表演吸引{}人围观",
        ],
        "直播切片": [
            "直播间最搞笑的{}个瞬间",
            "这段直播笑了{}遍还想看",
            "主播的{}个名场面合集",
            "直播间{}万人一起笑疯了",
            "这个主播太有才了！看了{}遍",
        ],
        "实用技巧": [
            "这个技巧{}%的人不知道",
            "生活小妙招｜第{}个太实用了",
            "学会这{}招，省钱又省事",
            "家里有{}样东西千万别扔",
            "老师傅教你{}个实用技能",
        ],
        "手工制作": [
            "花{}元自己做，比买的还好",
            "手工达人的第{}个作品",
            "{}分钟教你做一个实用小物件",
            "废物利用｜{}个创意改造",
            "手艺人的日常｜第{}天",
        ],
        "乡村美食": [
            "农家{}做法，好吃到舔盘",
            "大锅饭的魅力｜做了{}个菜",
            "乡下的{}种特色美食",
            "婆婆做的{}，城里买不到的味道",
            "赶集买了{}斤肉，做一大桌菜",
        ],
        "搞笑日常": [
            "和家人的{}个搞笑瞬间",
            "笑了{}遍还想看的沙雕日常",
            "今天的快乐由这{}个片段承包",
            "村里的{}个搞笑故事",
            "这个视频我转发了{}次",
        ],
        "正能量": [
            "坚持第{}天，生活真的变好了",
            "这{}句话改变了我的人生",
            "努力的第{}天，终于看到希望",
            "普通人的{}个温暖瞬间",
            "加油！你比想象中优秀{}倍",
        ],
        "户外赶海": [
            "赶海收获{}斤海鲜，太开心了",
            "跟着渔民出海{}天的收获",
            "退潮后发现了{}个宝贝",
            "赶海第{}天，运气爆棚！",
            "在海边捡了{}个小时",
        ],
        "家常菜": [
            "这道{}太下饭了，做了{}次了",
            "家常{}的做法，简单又好吃",
            "老婆做的{}，全家都爱吃",
            "{}分钟搞定一顿饭，好吃不贵",
            "这{}道家常菜，学会不用下馆子",
        ],
        "育儿分享": [
            "带娃的第{}天，太不容易了",
            "宝宝{}个月了，变化好大",
            "育儿干货｜{}个实用技巧",
            "和孩子的{}个温馨瞬间",
            "这个育儿方法试了{}天，有效！",
        ],
        "汽车改装": [
            "花{}元改装完成，效果太好了",
            "改装第{}步，越来越帅了",
            "这辆车改装花了{}天",
            "{}元的车改装后像{}万的",
            "新手改装指南｜{}个入门项目",
        ],
        "钓鱼": [
            "钓了{}个小时，收获满满",
            "今天钓到{}斤大鱼！",
            "钓鱼第{}天，终于开竿了",
            "这个钓点太绝了｜去了{}次",
            "野钓{}小时，最后一杆惊喜",
        ],
        "广场舞": [
            "跳了{}天广场舞，身体变好了",
            "最新广场舞教学｜{}步学会",
            "这个舞曲太火了｜{}万人跟跳",
            "大妈们的广场舞也太整齐了",
            "广场舞大赛第{}名的表演",
        ],
        "小生意": [
            "摆摊第{}天，终于赚钱了",
            "月入{}的小生意分享",
            "这个小生意投入只要{}元",
            "做了{}天后，有了第一个回头客",
            "小本生意{}个月的收入变化",
        ],
    }
    for keyword in KUAISHOU_KEYWORDS:
        templates = title_templates.get(keyword, [
            f"{keyword}分享｜第{{}}期",
            f"关于{keyword}的{{}}个故事",
            f"{keyword}合集｜{{}}个精彩片段",
            f"我的{keyword}日记｜第{{}}天",
            f"{keyword}教程｜{{}}步搞定",
        ])
        num_notes = random.randint(15, 30)
        for _ in range(num_notes):
            template = random.choice(templates)
            nums = [random.randint(1, 30) for _ in range(template.count("{}"))]
            title = template.format(*nums) if nums else template
            is_hot = random.random() < 0.12
            if is_hot:
                likes = random.randint(8000, 80000)
                collects = random.randint(2000, 15000)
                comments = random.randint(500, 8000)
            else:
                likes = random.randint(100, 10000)
                collects = random.randint(30, 3000)
                comments = random.randint(10, 1000)
            content_type = random.choices(content_types, weights=[0.90, 0.10])[0]
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            ts = now - timedelta(days=days_ago, hours=hours_ago)
            extra_tags = random.sample(
                [k for k in KUAISHOU_KEYWORDS if k != keyword],
                k=random.randint(0, 3),
            )
            notes.append({
                "title": title,
                "keyword": keyword,
                "likes": likes,
                "collects": collects,
                "comments": comments,
                "type": content_type,
                "tags": [keyword] + extra_tags,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "platform": "kuaishou",
            })
    random.shuffle(notes)
    return notes


def generate_bilibili_data():
    """生成B站模拟数据"""
    print("[*] 生成B站模拟数据...")
    notes = []
    now = datetime.now()
    content_types = ["视频", "图文"]
    title_templates = {
        "二次元": [
            "这部番看了{}遍还想看",
            "二次元日常｜第{}天cos记录",
            "新番推荐｜本季{}部必追",
            "二次元穿搭分享｜第{}套",
            "漫展vlog｜拍了{}个coser",
        ],
        "鬼畜": [
            "全站最火鬼畜｜{}万播放",
            "这个鬼畜素材太经典了｜第{}版",
            "{}秒入洗脑循环",
            "鬼畜大作！花了{}天制作",
            "电子{}来了！全站刷屏",
        ],
        "知识区": [
            "{}分钟了解一个冷知识",
            "这个知识{}%的人不知道",
            "硬核科普｜关于{}的一切",
            "看完这{}分钟，涨知识了",
            "为什么{}？用科学解释给你听",
        ],
        "游戏实况": [
            "通关花了{}个小时，太难了",
            "游戏实况｜第{}期",
            "这个操作连续失败{}次后终于成了",
            "全网最快通关！只用了{}分钟",
            "{}连胜记录！这局太精彩了",
        ],
        "动漫混剪": [
            "燃向混剪｜剪了{}个小时",
            "催泪向混剪｜用了{}部番素材",
            "这个混剪看哭了{}万人",
            "动漫名场面合集｜{}个经典瞬间",
            "用{}首BGM剪了这部番的高燃时刻",
        ],
        "科技数码": [
            "这个产品等了{}年终于出了",
            "花{}元的数码产品值不值得买",
            "科技新品测评｜{}款横评",
            "数码好物推荐｜{}元以内",
            "这个配置玩{}帧率有多高",
        ],
        "美食制作": [
            "在家做{}，比饭店还好吃",
            "花{}元做一桌大餐",
            "挑战{}分钟做完一顿饭",
            "跟着大厨学做{}，零失败",
            "宿舍美食｜{}分钟搞定",
        ],
        "影视解说": [
            "{}分钟看完一部神作",
            "这部电影看了{}遍才看懂",
            "年度最佳影片｜{}部推荐",
            "解说一部评分{}的冷门佳片",
            "这个导演的{}部作品都是神作",
        ],
        "音乐翻唱": [
            "翻唱《{}》，希望大家喜欢",
            "练了{}天终于录出满意版本",
            "吉他弹唱｜学了{}个月的成果",
            "ACG翻唱合集｜{}首经典歌曲",
            "和朋友合唱｜练了{}天的默契",
        ],
        "手绘教程": [
            "画了{}个小时的作品分享",
            "零基础绘画教程｜第{}课",
            "用{}种颜色画出绝美作品",
            "临摹大师作品｜花了{}天",
            "数字绘画入门｜{}步搞定",
        ],
        "大学生活": [
            "大学日常vlog｜第{}天",
            "宿舍生活的{}个搞笑瞬间",
            "大学{}年最后悔的事",
            "期末复习第{}天，要秃了",
            "校园探秘｜发现{}个隐藏打卡点",
        ],
        "编程教学": [
            "{}分钟入门Python",
            "零基础学编程｜第{}课",
            "这个bug找了{}个小时",
            "用{}行代码实现一个小项目",
            "程序员的日常｜第{}天",
        ],
        "历史科普": [
            "{}分钟了解一段冷门历史",
            "历史上最离谱的{}件事",
            "这个历史真相{}%的人不知道",
            "用动画还原{}年前的故事",
            "古代的{}其实是这样的",
        ],
        "开箱测评": [
            "花{}元买的东西值不值",
            "开箱测评｜第{}期",
            "这个产品等了{}个月终于到了",
            "{}款同类产品横评对比",
            "买了{}样东西，哪个最值",
        ],
        "虚拟主播": [
            "V圈名场面｜{}个经典瞬间",
            "这个虚拟主播也太可爱了｜{}万粉",
            "V圈新人出道｜关注第{}天",
            "虚拟主播唱歌合集｜{}首推荐",
            "和V友们的{}个快乐时刻",
        ],
    }
    for keyword in BILIBILI_KEYWORDS:
        templates = title_templates.get(keyword, [
            f"{keyword}分享｜第{{}}期",
            f"关于{keyword}的{{}}个精彩瞬间",
            f"{keyword}合集｜{{}}个推荐",
            f"我的{keyword}日记｜第{{}}天",
            f"{keyword}入门指南｜{{}}步学会",
        ])
        num_notes = random.randint(15, 30)
        for _ in range(num_notes):
            template = random.choice(templates)
            nums = [random.randint(1, 30) for _ in range(template.count("{}"))]
            title = template.format(*nums) if nums else template
            is_hot = random.random() < 0.13
            if is_hot:
                likes = random.randint(8000, 60000)
                collects = random.randint(3000, 25000)
                comments = random.randint(800, 6000)
            else:
                likes = random.randint(100, 10000)
                collects = random.randint(50, 4000)
                comments = random.randint(15, 1200)
            content_type = random.choices(content_types, weights=[0.80, 0.20])[0]
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            ts = now - timedelta(days=days_ago, hours=hours_ago)
            extra_tags = random.sample(
                [k for k in BILIBILI_KEYWORDS if k != keyword],
                k=random.randint(0, 3),
            )
            notes.append({
                "title": title,
                "keyword": keyword,
                "likes": likes,
                "collects": collects,
                "comments": comments,
                "type": content_type,
                "tags": [keyword] + extra_tags,
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "platform": "bilibili",
            })
    random.shuffle(notes)
    return notes


def main():
    print("=" * 50)
    print("多平台热点监控 - 数据采集")
    print("=" * 50)

    session = requests.Session()
    all_notes = []

    # 先尝试爬取真实数据（小红书）
    print("\n[1/2] 尝试抓取小红书数据...")
    for i, kw in enumerate(KEYWORDS):
        print(f"  ({i+1}/{len(KEYWORDS)}) 关键词: {kw}")
        notes = scrape_keyword(kw, session)
        # 给真实数据也加上 platform 字段
        for n in notes:
            n["platform"] = "xiaohongshu"
        all_notes.extend(notes)
        time.sleep(random.uniform(2, 5))  # 请求间隔，降低被封风险

    # 如果真实数据不足，使用模拟数据
    if len(all_notes) < 50:
        print(f"\n[!] 真实数据不足（仅{len(all_notes)}条），切换到模拟数据模式")
        all_notes = generate_demo_data()
    else:
        print(f"\n[√] 成功采集 {len(all_notes)} 条小红书笔记数据")

    # 生成其他平台的模拟数据
    print("\n[2/2] 生成其他平台模拟数据...")
    douyin_notes = generate_douyin_data()
    kuaishou_notes = generate_kuaishou_data()
    bilibili_notes = generate_bilibili_data()

    all_notes.extend(douyin_notes)
    all_notes.extend(kuaishou_notes)
    all_notes.extend(bilibili_notes)

    # 构造输出数据
    xhs_count = len([n for n in all_notes if n.get("platform") == "xiaohongshu"])
    dy_count = len(douyin_notes)
    ks_count = len(kuaishou_notes)
    bl_count = len(bilibili_notes)

    data = {
        "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "keywords": KEYWORDS,
        "douyin_keywords": DOUYIN_KEYWORDS,
        "kuaishou_keywords": KUAISHOU_KEYWORDS,
        "bilibili_keywords": BILIBILI_KEYWORDS,
        "total_notes": len(all_notes),
        "notes": all_notes,
    }

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\n[√] 数据已保存到 {DATA_FILE}")
    print(f"    共 {len(all_notes)} 条笔记")
    print(f"    小红书: {xhs_count} | 抖音: {dy_count} | 快手: {ks_count} | B站: {bl_count}")
    print(f"    更新时间: {data['update_time']}")


if __name__ == "__main__":
    main()
