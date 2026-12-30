# Punctual - App Store listing (v1.0.7, Traditional Chinese / zh-Hant)

One listing for Taiwan and Hong Kong. UI words quoted here match `zh-Hant-1..3.json`
(to be merged into the String Catalogs). Translated by Claude, not checked by a native speaker.

Character limits: name 30 · subtitle 30 · promo 170 · keywords 100 · description 4000.
Rules: no price, discount or "free" (免費) in name, subtitle, keywords, promo or captions;
free only in the description. No other platform names. Counts are Python `len()`.

## App Name (17/30)
Punctual - 智慧起床鬧鐘

## Subtitle (13/30)
假日輕鬆略過，上班日照常響

<!-- 起床鬧鐘 is an autocomplete suggestion in both TW and HK; 假日 is read the same way in both
     (國定假日 is TW, 公眾假期 is HK, both go to keywords). No shift-rotation promise. -->

## Promotional Text (59/170)
每個鬧鐘都有即時倒數，響鈴前先收到預先提醒，點一下就能只略過今天，明天照常響鈴。採用Apple的AlarmKit打造。

## Keywords (92/100)
國定假日,公眾假期,連假,行事曆,放假,排班,賴床,倒數,特休,年假,紅日,返工,睡過頭,稍後提醒,小工具,靜音,日曆,春節,鬧鈴,提醒,早晨,工作日,鈴聲,延遲響鬧,睡眠,旅行,作息

<!-- From autocomplete (hints.py, 24 Dec 2026): 國定假日 (tw: 國定假日鬧鐘), 公眾假期 (hk), 連假, 行事曆,
     放假, 排班, 賴床, 倒數, 特休, 假期-type queries. From holiday/leave vocabulary, not autocomplete:
     年假, 紅日, 返工 (hk "返工" suggests only itself), 睡過頭, 稍後提醒, 小工具, 靜音, 日曆, 春節,
     颱風假, 提醒, 早晨, 工作日, 鈴聲, 延遲響鬧 (HK snooze), 睡眠, 旅行, 作息. 補班 left out (no make-up workdays in Taiwan since 2026).
     No word repeats one in the name or subtitle. -->

## Description
Punctual是Apple「時鐘」一直沒能做到的聰明鬧鐘。清楚看到鬧鐘何時響，響鈴前先收到預先提醒，只想休一天就只略過那一天，明天照常響鈴。

每個鬧鐘App都有的問題
iOS只能略過一種鬧鐘，也就是睡眠排程裡的起床鬧鐘。其他鬧鐘遇到休假日，你只能關掉它，再祈禱自己記得重新開啟。Punctual讓每一個鬧鐘都享有Apple只給一個鬧鐘的待遇。

略過今天，明天不怕忘
點一下，只略過今天這一次。明天鬧鐘照樣開啟，畫面會以綠色顯示「今天已略過 · 鬧鐘仍開啟」，改變主意時還可以按「還原」。你可以從鬧鐘卡片、預先提醒通知，或直接從鎖定畫面略過。

隨時知道何時響鈴
每個鬧鐘都顯示即時倒數，例如「7小時42分後響鈴」，連你還在選時間時也會即時更新。半夜不用再心算。

響鈴前先提醒你
每個鬧鐘響鈴前，會先傳來一則通知，上面就有略過按鈕。躺在床上就能決定，不必等鈴聲響起。

靜音模式和專注模式下也會響
Punctual以Apple的AlarmKit打造，響鈴方式就像內建的「時鐘」，靜音模式、專注模式都擋不住。

永久免費的核心功能
不限數量的鬧鐘、即時倒數、預先提醒、略過今天，以及最長15分鐘、可自訂長度的稍後提醒，全部免費。沒有廣告、不用帳號、不追蹤。所有資料都留在你的裝置上。

PUNCTUAL PRO：想要更多的時候
• 假期暫停：依日期範圍暫停鬧鐘，之後自動恢復
• 自訂預先提醒時間、多次預先提醒，還能寫自己的訊息
• 更長的稍後提醒：最長60分鐘，超越系統的15分鐘上限
• 起床確認：停止鬧鐘5分鐘後，會以靜音通知詢問你是否起床。請點一下「我起床了」，否則鬧鐘會再響一次
• 鬧鐘群組：整組一次略過或暫停
• 行事曆自動略過：你選擇的行事曆（例如節日或年假行事曆）有整天行程時，自動略過鬧鐘；事前會通知你，也可以按「照常響鈴」
• 主題、強調色、可替換的App圖像
• 自訂聲音：輸入自己的音訊，作為預先提醒和鬧鐘聲

付款方式自由選：月訂、年訂，或一次性買斷。不喜歡訂閱的話，買斷後永遠是你的。只是個鬧鐘，何必一直付租金。

隱私至上的設計
沒有帳號、沒有分析、沒有追蹤。你的鬧鐘資料不會離開你的裝置。

關於可靠性，老實說
沒有任何鬧鐘App能保證一定響鈴。鬧鐘何時響起最終由iOS決定，手機若已關機或電量耗盡，就完全無法響鈴。絕對不能錯過的事，請另外再設一個獨立的鬧鐘。

需要iOS 26或以上版本（Punctual以Apple的AlarmKit框架打造）。

訂閱詳情
Punctual Pro提供月訂或年訂的自動續訂訂閱項目，也可以一次性買斷。款項會在確認購買時向你的Apple帳號收取。除非在目前訂閱期結束至少24小時前關閉自動續訂，否則訂閱項目會自動續訂；你可以隨時在Apple帳號設定中管理或取消訂閱。購買前，App內會顯示目前價格。

使用條款：https://punctualalarm.com/terms.html
隱私權政策：https://punctualalarm.com/privacy.html
支援與常見問題：https://punctualalarm.com/support.html

有問題嗎？contact@arinitsolutions.com · punctualalarm.com

## What's New (v1.0.7)
Punctual現在會說繁體中文了，鬧鐘、通知、小工具和鎖定畫面都是中文。想用別的語言，隨時可以在Punctual的「設定」裡更換。

## What's New (confirmation, postponed)
略過今天的鬧鐘，現在會多問你一次。以前只要半夢半醒間在預先提醒通知或鎖定畫面上點到「略過今天」，早上的鬧鐘就安靜了。現在Punctual會先跟你確認：點「是，略過」才會略過；點「不，保留」，鬧鐘就照原定時間響。在Apple Watch上，仍然是點一下就好。

## Other ASC fields
- Primary category: Utilities · Secondary: Lifestyle
- Age rating: 4+
- Marketing URL: https://punctualalarm.com/
- Support URL: https://punctualalarm.com/support.html
- Privacy Policy URL: https://punctualalarm.com/privacy.html
