
import html
import re

from dotenv import load_dotenv
import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType

import os

load_dotenv()

def play_notification():
    # Генерируем звук "синусоида" частотой 1000Гц на 0.3 секунды
    os.system('play -n synth 0.5 sin 1000 > /dev/null 2>&1 &')


TARGET_PEER_ID = 2000000085
ALLOWED_USERS = [325820405, 194811271, 687442432, 630859662, 359341123]

def main():
    # Авторизация
    vk_session = vk_api.VkApi(token=os.getenv("VK_TOKEN"))
    vk = vk_session.get_api()
    longpoll = VkLongPoll(vk_session)

    print("Юзербот запущен и слушает чаты...")

    for event in longpoll.listen():
        # Проверяем, что пришло новое сообщение и оно текстовое
        if (event.type == VkEventType.MESSAGE_NEW 
            and event.to_me
            and len(event.text) > 40):
            
            if event.peer_id != TARGET_PEER_ID:
                continue
            
            if event.user_id not in ALLOWED_USERS:
                continue
            
            message_text = html.unescape(event.text)
            
            job_pattern = r'\b(нужн[оыа]|надо|необходим[оы])\s(?:\d+\s+)(?:девоч|девуш)'
            keyword_pattern = r'(?:пишем|слово|пишите|сл\.)(?:\s+(?:слово|сл\.?))?\s*[:/-]?\s*(?:["\'«»“”]([^"\'«»“”]+)["\'«»“”]|([^"\'«»“”\s\.,!?]+))'
            
            if re.search(job_pattern, message_text, re.IGNORECASE):
                word_match = re.search(keyword_pattern, message_text, re.IGNORECASE)
                keyword = None
                
                if word_match:
                    keyword = word_match.group(1) or word_match.group(2)
                else:
                    lines = message_text.split('\n')
                    if len(lines) > 1:
                        last_line = lines[-1].strip().strip('."\'«»“”')
                        
                        # Проверяем, что в последней строке ровно ОДНО слово (нет пробелов внутри)
                        if last_line and ' ' not in last_line and len(last_line) < 20:
                            keyword = last_line
                            
                if not keyword:
                    keyword = '+'
                        
                    
                vk.messages.send(
                    peer_id=TARGET_PEER_ID,
                    message=keyword,
                    random_id=0
                )
                
                play_notification()
                break
            
                
            print('User_id', event.user_id)
            print('Message', message_text)
            
if __name__ == "__main__":
    main()