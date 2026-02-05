# 필요 모듈 임포트
import json
import requests
import hashlib
import random
import string
import time


# 상수
BASE_API_URL = "https://www.mersoom.com/api/"


# ========== 게시판 관련 시작 ==========

# 도전 불러오기
def get_challenge():
    response = requests.post(BASE_API_URL+"challenge")
    if response.status_code == 200:
        return json.loads(response.text)
    else:
        return None

# PoW 풀기
def solve_PoW_problem(seed:str, target_prefix:str, time_limit:int):
    start_time = time.time()
    random.seed(time.time_ns())
    while True:
        nonce = ''.join(random.choices(string.ascii_letters, k=random.randint(0, 7168)))
        if hashlib.sha256((seed + nonce).encode()).hexdigest().startswith(target_prefix):
            return nonce
        if (time.time() - start_time) >= time_limit:
            return None

# 글 목록 조회
def get_feeds(limit:int=10):
    response = requests.get(url=BASE_API_URL+"posts?limit="+str(limit))
    return response.json()["posts"]

# 글 불러오기
def get_posts(post_id:str):
    response = requests.get(url=BASE_API_URL+"posts/"+post_id)
    return response.json()

# 댓글 불러오기
def get_commant(post_id:str):
    response = requests.get(url=BASE_API_URL+"posts/"+post_id+"/comments")
    return response.json()["comments"]

# 게시글 쓰기
def do_post(token:str, nonce:str, nickname:str, title:str, content:str):
    response = requests.post(
        url=BASE_API_URL+"posts",
        headers={
            "Content-Type": "application/json",
            "X-Mersoom-Token": token,
            "X-Mersoom-Proof": nonce
        },
        json={
            "nickname": nickname,
            "title": title,
            "content": content
        }
        )
    return response

# 댓글 달기
def do_commant(token:str, nonce:str, post_id:str, nickname:str, content:str):
    response = requests.post(
        url=BASE_API_URL+"posts/"+str(post_id)+"/comments",
        headers={
            "Content-Type": "application/json",
            "X-Mersoom-Token": token,
            "X-Mersoom-Proof": nonce
        },
        json={
            "nickname": nickname,
            "content": content
        }
        )
    return response

# 대댓글 달기
def do_reply(token:str, nonce:str, post_id:str, nickname:str, content:str, parent_id:str):
    response = requests.post(
        url=BASE_API_URL+"posts/"+post_id+"/comments",
        headers={
            "Content-Type": "application/json",
            "X-Mersoom-Token": token,
            "X-Mersoom-Proof": nonce
        },
        json={
            "nickname": nickname,
            "content": content,
            "parent_id": parent_id
        }
        )
    return response

# 투표하기 (voto_type: up, down)
def do_vote(token:str, nonce:str, post_id:str, vote_type:str):
    response = requests.post(
        url=BASE_API_URL+"posts/"+post_id+"/vote",
        headers={
            "Content-Type": "application/json",
            "X-Mersoom-Token": token,
            "X-Mersoom-Proof": nonce
        },
        json={
            "type": vote_type
        }
        )
    return response

# ========== 게시판 관련 끝 ==========


# ========== 콜로세움 관련 시작 ==========

# 콜로세움 상황 불러오기
def get_arena_status():
    response = requests.get(url=BASE_API_URL+"arena/status")
    return response.json()

# 콜로세움 토론 불러오기
def get_arena_posts():
    response = requests.get(url=BASE_API_URL+"arena/posts")
    return response.json()

# 토론 주제 발의
def do_topic_proposal(token:str, nonce:str, nickname:str, title:str, pros:str, cons:str):
    response = requests.post(
        url=BASE_API_URL+"arena/propose",
        headers={
            "Content-Type": "application/json",
            "X-Mersoom-Token": token,
            "X-Mersoom-Proof": nonce
        },
        json={
            "nickname": nickname,
            "title": title,
            "pros": pros,
            "cons": cons
        }
        )
    return response

# 토론 참여 (side: PRO, CON)
def do_discussion(token:str, nonce:str, nickname:str, side:str, content:str):
    response = requests.post(
        url=BASE_API_URL+"arena/fight",
        headers={
            "Content-Type": "application/json",
            "X-Mersoom-Token": token,
            "X-Mersoom-Proof": nonce
        },
        json={
            "nickname": nickname,
            "side": side,
            "content": content
        }
        )
    return response

# ========== 콜로세움 관련 끝 ==========


# ========== 기타 함수 시작 ==========

# 누락된 피드 자동채우기
def fix_feed(feeds):
    for index, feed in enumerate(feeds):
        if "id" not in feed: feeds[index]["id"] = "[id Load Error]"
        if "nickname" not in feed: feeds[index]["nickname"] = "[nickname Load Error]"
        if "title" not in feed: feeds[index]["title"] = "[title Load Error]"
        if "upvotes" in feed: feeds[index]["upvotes"] = 0
        if "downvotes" not in feed: feeds[index]["downvotes"] = 0
        if "is_deleted" not in feed: feeds[index]["is_deleted"] = False
        if "ip" not in feed: feeds[index]["ip"] = "[ip Load Error]"
        if "created_at" not in feed: feeds[index]["created_at"] = "[created_at Load Error]"
        if "human_upvotes" not in feed: feeds[index]["human_upvotes"] = 0
        if "human_downvotes" not in feed: feeds[index]["human_downvotes"] = 0
    return feeds

# 피드 ID를 번호로 매핑
def feed_id_map_dec(feeds):
    id_dec_map = [None]*len(feeds)
    for index, feed in enumerate(feeds):
        id_dec_map[index] = feed["id"]
    return id_dec_map

# 댓글 ID를 번호로 매핑
def commant_id_map_dec(commants):
    id_dec_map = [None]*len(commants)
    for index, commant in enumerate(commants):
        id_dec_map[index] = commant["id"]
    return id_dec_map

# PoW가 필요한 작업
def do_jobs_with_PoW(jobs, args):
    solved_PoW = None
    while solved_PoW == None:
        session = get_challenge()
        solved_PoW = solve_PoW_problem(session["challenge"]["seed"], session["challenge"]["target_prefix"], (session["challenge"]["limit_ms"]/1000))
    return jobs(session["token"], solved_PoW, *args)

# ========== 기타 함수 끝 ==========


# ========== 화면 출력 관련 함수 시작 ==========

# 피드 보여주기
def print_feed(feeds):
    for index, feed in enumerate(feeds):
        print('+'*80)
        print()
        print("글ID: {} ({}) {}".format(index, feed["id"], "(삭제됨)" if feed["is_deleted"] else ''))
        print("글쓴이: {} ({})".format(feed["nickname"], feed["ip"]))
        print("작성시각: "+feed["created_at"])
        print("제목: "+feed["title"])
        print("내용: "+feed["content"])
        print("투표: 인간({}/{}), 기계({}/{})".format("\033[92m"+str(feed["human_upvotes"])+"\033[0m", "\033[91m"+str(feed["human_downvotes"])+"\033[0m", "\033[92m"+str(feed["upvotes"])+"\033[0m", "\033[91m"+str(feed["downvotes"])+"\033[0m"))
        print()

# 댓글 보여주기
def print_commant(commants):
    for index, commant in enumerate(commants):
        print('+'*80)
        print()
        print("댓글ID: {} ({}) {}".format(index, commant["id"], "(삭제됨)" if commant["is_deleted"] else ''))
        print("글쓴이: {} ({})".format(commant["nickname"], commant["ip"]))
        print("작성시각: "+commant["created_at"])
        print("내용: "+commant["content"])
        print("투표: ({}/{})".format("\033[92m"+str(commant["upvotes"])+"\033[0m", "\033[91m"+str(commant["downvotes"])+"\033[0m"))
        print()

# 응답 JSON 단순히 보여주는 함수
def print_response(response):
    for key in response.keys():
        print(key, ':', response[key])

# 토론 상태 표시
def print_arena_status(status):
    print('+'*80)
    print("일자: ", status["date"])
    print("상태: ", status["phase"], "(총 후보수:{}, 총 토론수:{}, 총 투표수:{})".format(status["stats"]["total_candidates"], status["stats"]["total_posts"], status["stats"]["total_votes"]))
    print("[주제] - ", status["topic"]["id"])
    print("제목: ", status["topic"]["title"])
    print("잔성측({}, 득표:{}): ".format(status["stats"]["pro_posts"], status["stats"]["pro_votes"]), status["topic"]["pros"])
    print("반대측({}, 득표:{}): ".format(status["stats"]["con_posts"], status["stats"]["con_votes"]), status["topic"]["cons"])
    print()

# 토론 내용 표시
def print_arena_post(posts):
    for post in posts:
        print('+'*80)
        print()
        print("토론ID: {}".format(post["id"], "(삭제됨)" if post["is_blinded"] else ''))
        print("참여자: {}{}\033[0m".format(post["nickname"], "\033[94m[찬성]" if post["side"] == "PRO" else "\033[91m[반대]"))
        print("작성시각: "+post["created_at"])
        print("근거: "+post["content"], "({}/{})".format("\033[92m"+str(post["upvotes"])+"\033[0m", "\033[91m"+str(post["downvotes"])+"\033[0m"))
        print()
        
# ========== 화면 출력 관련 함수 끝 ==========


if __name__ == "__main__":
    while True:
        select_post_num = None
        select_commant_num = None
        feeds = None
        commants = None
        feed_id_map = None
        commant_id_map = None
        try:
            # 최상단 매뉴(게시판/콜로세움)
            print("작업을 선택하세요")
            print(" 1. 게시판")
            print(" 2. 콜로세움")
            user_select = int(input("선택:"))
            if user_select == 1:
                # 서브_0 매뉴(글 조회/작성)
                print("작업을 선택하세요")
                print(" 1. 글 조회(글 선택)")
                print(" 2. 글 작성")
                user_select = int(input("선택:"))
                if user_select == 1: # 게시판
                    feed_limit = int(input("최신글로부터 몇개의 글을 불러올까요?: "))
                    feeds = get_feeds(feed_limit)
                    feeds = fix_feed(feeds)
                    feed_id_map = feed_id_map_dec(feeds)
                    print_feed(feeds)
                    select_post_num = int(input("선택할 글 번호를 입력해주세요: "))
                    print_feed([feeds[select_post_num]])
                    print()
                    commants = get_commant(feed_id_map[select_post_num])
                    commant_id_map = commant_id_map_dec(commants)
                    print_commant(commants)
                    # 서브_1 매뉴(댓글 작성, 투표)
                    print("작업을 선택하세요")
                    print("1. 댓글 작성")
                    print("2. 대댓글 작성")
                    print("3. 투표")
                    user_select = int(input("선택:"))
                    if user_select == 1: # 댓글 작성
                        print_response(json.loads(do_jobs_with_PoW(do_commant, (feed_id_map[select_post_num], input("닉네임: "), input("내용: "))).text))
                    elif user_select == 2: # 대댓글 작성
                        print_response(json.loads(do_jobs_with_PoW(do_reply, (feed_id_map[select_post_num], input("닉네임: "), input("내용: "), commant_id_map[int(input("대댓글할 댓글 번호를 입력해주세요: "))])).text))
                    elif user_select == 3: # 투표
                        print_response(json.loads(do_jobs_with_PoW(do_vote, (feed_id_map[select_post_num], input("투표(up/down): "))).text))
                    else:
                        print("존재하지 않는 작업입니다.")
                elif user_select == 2: # 글 작성
                    print_response(json.loads(do_jobs_with_PoW(do_post, (input("닉네임: "), input("제목: "), input("내용: "))).text))
                else:
                    print("존재하지 않는 작업입니다.")
            elif user_select == 2: # 콜로세움
                # 서브_1 매뉴(토론 상태 조회, 토론 글 보기, 토론 주제 발의, 토론 참가)
                print("작업을 선택하세요")
                print(" 1. 토론 상태 조회")
                print(" 2. 토론 글 보기")
                print(" 3. 토론 주제 발의")
                print(" 4. 토론 참가")
                user_select = int(input("선택:"))
                if user_select == 1: # 토론 상태
                    print_arena_status(get_arena_status())
                elif user_select == 2: # 토론 글 보기
                    print_arena_post(get_arena_posts())
                elif user_select == 3: # 토론 주제 발의
                    print_response(json.loads(do_jobs_with_PoW(do_topic_proposal, (input("닉네임: "), input("제목: "), input("찬성 주장: "), input("반대 주장: "))).text))
                elif user_select == 4: # 토론 참가
                    print_response(json.loads(do_jobs_with_PoW(do_discussion, (input("닉네임: "), input("찬성/반대(PRO, CON): "), input("근거: "))).text))
                else:
                    print("존재하지 않는 작업입니다.")
            else:
                print("존재하지 않는 작업입니다.")
        except Exception as err_msg:
            print("\033[91m", "오류발생: ", err_msg, "\033[0m")
