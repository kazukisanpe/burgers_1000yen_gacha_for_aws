# coding:utf-8

import os
import random
import json
from linebot import LineBotApi
from linebot.models import TextSendMessage
from bs4 import BeautifulSoup

from bs4.element import PageElement
import requests
import re

# 環境変数からLINE Botのチャネルアクセストークンを取得
LINE_CHANNEL_ACCESS_TOKEN = os.environ['LINE_CHANNEL_ACCESS_TOKEN']
# チャネルアクセストークンを使用して、LineBotApiのインスタンスを作成
LINE_BOT_API = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)

def lambda_handler(event, context):
  try:
    # LINEからメッセージを受信
    if event['events'][0]['type'] == 'message':
      # メッセージタイプがテキストの場合
      if event['events'][0]['message']['type'] == 'text':
        # リプライ用トークン
        replyToken = event['events'][0]['replyToken']
        # 受信メッセージ
        messageText = event['events'][0]['message']['text']
        print('リプライ用トークン:'+replyToken)
        print('受信メッセージ:'+messageText)
        # メッセージを返信
        LINE_BOT_API.reply_message(replyToken, TextSendMessage(text=burgerGacha()))
  
  # エラーが起きた場合
  except Exception as e:
    print(e)
    return {'statusCode': 500, 'body': json.dumps('Exception occurred.')}
  
  return {'statusCode': 200, 'body': json.dumps('Reply ended normally.')}


###############################################
#1000円以内バーガーガチャのテキスト作成
###############################################
def burgerGacha():
    #############################################################
    # データの処理
    #############################################################
    # Webページを取得して解析する
    load_url = "https://www.mcdonalds.co.jp/menu/burger/"
    html = requests.get(load_url)
    soup = BeautifulSoup(html.content, "html.parser")
    menu_mac_list = soup.find_all("strong", class_='product-list-card-name font-bold mt-2 mb-2 mb-4:md')
    price_mac_list = soup.find_all("span", class_='product-list-card-price-number text-2xl font-extrabold')

    #############################################################
    # 1000円ちょいガチャ
    #############################################################
    ##メニューと値段をリスト化する
    # メニューと値段の全リスト
    all_list = []
    # ループカウンタ
    for i in range(len(menu_mac_list)):
        # 要素番号、メニュー、値段のリストを作成
        menu_and_price_list = [i,menu_mac_list[i].text,price_mac_list[i].text]
        # 上記リストごとリストに追加
        all_list.append(menu_and_price_list)
        i + 1 # ループ回数を記憶

    ## 1000円ガチャ用のリストを作成
    # 総額を管理する総計管理変数
    menu_sum_price = 0
    # 出力用リストの作成
    out_list = []
    # ループ抜けフラグ
    loop_flg = 0
    # メニューと値段を配列からランダム値で選定し、1000円ガチャを作成
    while loop_flg == 0:
        #ランダム値範囲
        print("ランダム値範囲 : 0 ~ " + str(len(all_list)-1))
        #ランダム値生成
        rand_int = random.randint(0, len(all_list)-1)
        print("ランダム値 : " + str(rand_int))
        for i in range(len(all_list)):
            # ランダム値と要素数が同じとき
            if(all_list[i][0] == rand_int):
                # 総計管理変数に値段を追加
                # print("選択された商品名：" + all_list[i][1])
                # print("選択された商品の値段：" + all_list[i][2].replace("~",""))
                menu_sum_price += int(all_list[i][2].replace("~",""))
                # 総額が1000円以上の時は今回追加したメニューの金額を差し引く
                if(menu_sum_price > 1000):
                    menu_sum_price -= int(all_list[i][2].replace("~",""))
                    loop_flg = 1
                    # 総額が850円以下の時はガチャを続ける
                    if(menu_sum_price < 850):
                        loop_flg = 0
                    break
                # 出力用リストにメニューと値段のリストを追加
                out_list_data = [all_list[i][1],all_list[i][2].replace("~","")]
                out_list.append(out_list_data)

    ## リストを出力する
    line_text = ""
    for i in range(len(out_list)):
        line_text += "メニュー:" + out_list[i][0] + "\n"
        line_text +="値段   :" + out_list[i][1] + "円\n"

    # 総計額の出力
    text_sum_price = "\n総計   :" + str(menu_sum_price) + "円"
    line_text += text_sum_price
    print("返却文字列：\n" + line_text)
    return line_text