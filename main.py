import discord  # 디스코드 라이브러리 불러오기
from discord.ext import commands  # 명령어 및 Cog 기능 사용
import os  # 운영체제 기능 사용 (.env 읽기용)
import asyncio  # 비동기 실행용
from dotenv import load_dotenv  # .env 파일 읽기


# .env 파일 불러오기
load_dotenv()

# .env 안에 저장한 TOKEN 값 가져오기
TOKEN = os.getenv("TOKEN")


# 봇 권한(Intents) 설정

# 기본 권한 가져오기
intents = discord.Intents.default()

# 메시지 내용 읽기 권한 활성화
intents.message_content = True

# 서버 멤버 관련 이벤트 권한 활성화
# (입장/퇴장 감지용)
intents.members = True



# 봇 생성

bot = commands.Bot(
    command_prefix="!",  # 명령어 앞 문자 (!핑 등)
    intents=intents  # 위에서 설정한 권한 적용
)



# 봇 준비 완료 이벤트

@bot.event
async def on_ready():

    print(f"{bot.user} 로그인 완료!")
    print("봇 온라인!")



# 기능(Cog) 로드

async def main():

    # cogs 폴더 안 welcome.py 불러오기
    await bot.load_extension("cogs.welcome")

    # cogs 폴더 안 message_embed.py 불러오기
    await bot.load_extension("cogs.message_embed")
    
    # cogs 폴더 안 inquiry.py 불러오기
    await bot.load_extension("cogs.inquiry")


    # cogs 폴더 안 roles.py 불러오기
    await bot.load_extension("cogs.roles")

    # cogs 폴더 안 name.py 불러오기
    await bot.load_extension("cogs.name")

    # 봇 실행
    await bot.start(TOKEN)



# 프로그램 시작

asyncio.run(main())