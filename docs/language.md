# Что меняется при переключении Whisper с ru на en

[342 пары ответов](#ответы-по-записям) · [Ответы по отдельным окнам](../reference/paired.jsonl.gz) · [Код сравнения](../asrbench/metrics.py)

По одному запуску на каждом языке на одном Apple M4 с Metal. Сначала `ru`, затем `en`. Использовался файл весов из исходного русского прогона на GX10. Сверены библиотека, параметры, порядок входов и 405 контрольных сумм PCM для каждого языка. При повторном запуске менялось только значение `params.language`.

| Содержимое | Записей | Есть слова в обоих | Только ru | Только en | Ни в одном |
| --- | ---: | ---: | ---: | ---: | ---: |
| Цифровая тишина | 7 | 7 | 0 | 0 | 0 |
| Синтетический фон | 35 | 13 | 22 | 0 | 0 |
| Шумы | 156 | 149 | 7 | 0 | 0 |
| Музыка | 144 | 103 | 41 | 0 | 0 |
| **Всего** | 342 | 272 | 70 | 0 | 0 |

При переходе с ru на en текст исчез на 70 записях и появился на 0. В обратную сторону меняются местами только эти два столбца. Столбец «Есть слова в обоих» сообщает о наличии текста. Дословных совпадений среди таких пар было 0.

В качестве текста учитывалась любая буква или цифра после нормализации, в том числе в описаниях звука. После объединения окон непустые строки без букв и цифр встретились в 0 русских и 70 английских ответах. Именно поэтому подсчёт непустых строк и подсчёт ответов со словами могут дать разные результаты.

## Почему 272 и 271 не расходятся всего на одной записи

В английском запуске на GX10 непустыми после нормализации остались 271 из 342 ответов, а на M4 их 272. В 67 случаях в обоих английских прогонах были только символы. Ещё в четырёх случаях слова появились на M4, а в трёх исчезли. Таким образом, наличие слов различается на семи записях. Это сравнение двух платформ и двух файлов весов. Оно не входит в подсчёт переходов между языками на M4.

## Что зафиксировано

- whisper.cpp 1.9.5, коммит `d1be6fde11ac6e0407606b4e42fe72d34add8037`. Файл `ggml-large-v3-q4_0.bin`, SHA-256 `e002bafb9831c78dcee921e152611fb7e4d9c70d60f9eb46401783d3f861e7c3`.
- 42 записи тишины и синтетического фона и 300 записей шумов и музыки, всего 67,71 минуты. Пустой текст эталона не гарантирует отсутствия голоса в музыке.
- 405 одинаковых окон на каждом языке. Отрезки одной записи соединялись по номеру окна. Решение принималось для исходной записи. Разные длительности цифровой тишины порождают повторяющиеся окна, поэтому число окон нельзя использовать как число независимых примеров.
- Внешний VAD и перевод выключены. Контекст предыдущего окна сбрасывался. Ширина луча 5, температура 0 с шагом 0,2, пороги 0,6 и −1. [Порядок запуска](../README.md) и [пересчёт пар](../asrbench/metrics.py).
- На исходном GX10 использовались разные файлы весов и CUDA, а в полном парном опыте один файл и Metal. Этот опыт показывает, что получилось при смене языка в одной конкретной конфигурации. Он не разделяет вклад оборудования и весов в расхождения с прежними запусками и не измеряет устойчивость результатов от запуска к запуску.

## Проверка на CPU

До парного прогона на Apple M4 с Metal я проверил те же настройки на трёх записях без GPU. В таблице приведены ответы без нормализации.

| Запись | ru | en |
| --- | --- | --- |
| `silence:digital_zero_1s` | Субтитры создавал DimaTorzok | Thank you. |
| `silence:digital_zero_5s` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:noise_235594` | Доброе утро! | Good morning. Good morning. |

## Ответы по записям

Для каждой из 342 записей показан текст после объединения окон. Знаки препинания сохранены, чтобы было видно, почему часть ответов считалась пустой. В этих двух столбцах использован один файл весов на Apple M4 с Metal.

| Запись | ru | en |
| --- | --- | --- |
| `nonspeech:music_104225` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Ding!&#42; |
| `nonspeech:music_104588` | Музыка | ♪ |
| `nonspeech:music_107055` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_108248` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_109820` | Редактор субтитров А.Семкин Корректор А.Егорова | WAH WAH WAH WAH WAH WAH |
| `nonspeech:music_11361` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `nonspeech:music_11389` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_116388` | Субтитры сделал DimaTorzok | Thank you. |
| `nonspeech:music_121023` | Э-э-э-э-э-э-э-э-э-э-э! | ♪ ♪ |
| `nonspeech:music_121091` | Субтитры делал DimaTorzok | ♪ ♪ |
| `nonspeech:music_122485` | ДИНАМИЧНАЯ МУЗЫКА | . . . |
| `nonspeech:music_124999` | Субтитры создавал DimaTorzok | &#42;pop&#42; |
| `nonspeech:music_128645` | Субтитры создавал DimaTorzok | &#42;Squishy noises&#42; |
| `nonspeech:music_131620` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:music_134747` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `nonspeech:music_1406` | Играет музыка Играет музыка | &#42;Screaming&#42; |
| `nonspeech:music_141186` | Редактор субтитров А.Семкин Корректор А.Егорова | I'll see you next time. |
| `nonspeech:music_145449` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_146599` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:music_147998` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_148748` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `nonspeech:music_151006` | Субтитры сделал DimaTorzok | Thanks for watching! |
| `nonspeech:music_151810` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_152714` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;whistling&#42; |
| `nonspeech:music_166360` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_170670` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_170877` | Редактор субтитров А.Семкин Корректор А.Егорова | Subtitles by the Amara.org community |
| `nonspeech:music_171658` | Субтитры создал DimaTorzok | &#42;click&#42; |
| `nonspeech:music_172176` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:music_173075` | Редактор субтитров А.Семкин | ♪ |
| `nonspeech:music_17747` | Субтитры создавал DimaTorzok Редактор субтитров А.Семкин Корректор А.Егорова | ¶¶ ♪ |
| `nonspeech:music_178214` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_179694` | Субтитры создавал DimaTorzok | BELLS CHIMING BELLS CHIMING BELLS CHIMING |
| `nonspeech:music_181827` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_188040` | Субтитры создавал DimaTorzok | Subtitles by the Amara.org community |
| `nonspeech:music_1911` | Субтитры создавал DimaTorzok | ♪ ♪ |
| `nonspeech:music_192678` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `nonspeech:music_194172` | Субтитры сделал DimaTorzok | &#42;SNAP&#42; |
| `nonspeech:music_19437` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_19683` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Song&#42; |
| `nonspeech:music_1980` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:music_1982` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you for watching! |
| `nonspeech:music_201816` | Субтитры сделал DimaTorzok | &#42;Squish&#42; |
| `nonspeech:music_203749` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Humming&#42; |
| `nonspeech:music_203757` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_203790` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_205822` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Drumming&#42; |
| `nonspeech:music_208545` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_212693` | Редактор субтитров А.Семкин | Right. |
| `nonspeech:music_212987` | Редактор субтитров А.Семкин Корректор А.Егорова | © BF-WATCH TV 2021 |
| `nonspeech:music_212990` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Humming&#42; |
| `nonspeech:music_214302` | Субтитры создавал DimaTorzok | &#42;Humming&#42; |
| `nonspeech:music_215562` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;ding&#42; |
| `nonspeech:music_221787` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;knocking&#42; |
| `nonspeech:music_221788` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;beatboxing&#42; |
| `nonspeech:music_222552` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:music_232005` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;ding&#42; |
| `nonspeech:music_2323` | Редактор субтитров А.Семкин | ♪ |
| `nonspeech:music_233217` | Субтитры создавал DimaTorzok | &#42;whistling&#42; |
| `nonspeech:music_234739` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:music_237063` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_237903` | Редактор субтитров А.Семкин Корректор А.Егорова | . . . |
| `nonspeech:music_240932` | Субтитры создавал DimaTorzok Продолжение следует... | ♪♪ ♪♪ Thank you. |
| `nonspeech:music_248073` | Субтитры создавал DimaTorzok | I'm going to go get some more food. |
| `nonspeech:music_248202` | Продолжение следует... | ♪♪ |
| `nonspeech:music_255811` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ |
| `nonspeech:music_256081` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;music&#42; |
| `nonspeech:music_25613` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `nonspeech:music_257629` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `nonspeech:music_260204` | Субтитры создавал DimaTorzok | ♪♪ |
| `nonspeech:music_26088` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Ding&#42; |
| `nonspeech:music_264201` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_26875` | Субтитры создавал DimaTorzok | &#42;ding&#42; |
| `nonspeech:music_277397` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Squish&#42; |
| `nonspeech:music_28742` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;ding&#42; |
| `nonspeech:music_30149` | Редактор субтитров А.Семкин Корректор А.Егорова | © transcript Emily Beynon |
| `nonspeech:music_31321` | Продолжение следует... | Thanks for watching! |
| `nonspeech:music_31468` | Субтитры создавал DimaTorzok | ♪ ♪ ♪ ♪ ♪ ♪ |
| `nonspeech:music_31469` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Humming&#42; |
| `nonspeech:music_315705` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_317000` | СПОКОЙНАЯ МУЗЫКА | ♪ ♪ |
| `nonspeech:music_324349` | Субтитры создавал DimaTorzok | &#42;click click click&#42; |
| `nonspeech:music_325030` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_328105` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you for watching! |
| `nonspeech:music_328721` | Субтитры создавал DimaTorzok | &#42;Alarm&#42; |
| `nonspeech:music_328822` | Субтитры сделал DimaTorzok | Thank you for watching! |
| `nonspeech:music_328857` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Drumming&#42; |
| `nonspeech:music_330901` | Субтитры создавал DimaTorzok | © transcript Emily Beynon |
| `nonspeech:music_337824` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_338777` | Музыка | ♪ ♪ |
| `nonspeech:music_340470` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Splash&#42; |
| `nonspeech:music_341167` | Продолжение следует... | ♪ ♪ |
| `nonspeech:music_342422` | ЗВОНОК ТЕЛЕФОНА | &#42;phone ringing&#42; |
| `nonspeech:music_348579` | Субтитры создавал DimaTorzok | &#42;scraping noises&#42; |
| `nonspeech:music_351285` | СПОКОЙНАЯ МУЗЫКА | ♪ ♪ |
| `nonspeech:music_352611` | ЗВОНОК ТЕЛЕФОНА | &#42;doorbell rings&#42; |
| `nonspeech:music_353853` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_364124` | Редактор субтитров А.Семкин | Thank you. |
| `nonspeech:music_366102` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;ding&#42; |
| `nonspeech:music_36761` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;slap&#42; |
| `nonspeech:music_36774` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;DUN&#42; |
| `nonspeech:music_368144` | ДИНАМИЧНАЯ МУЗЫКА | . . . |
| `nonspeech:music_368313` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_369292` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_369358` | Субтитры создавал DimaTorzok | ♪ ♪ |
| `nonspeech:music_371133` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_37248` | Музыка Музыка | ♪ |
| `nonspeech:music_377776` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Splash&#42; |
| `nonspeech:music_386453` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_386755` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_392621` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_396284` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;ding&#42; |
| `nonspeech:music_397914` | Субтитры создавал DimaTorzok | Hmmmmmmmmm |
| `nonspeech:music_399197` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_400163` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_400802` | Редактор субтитров А.Семкин Корректор А.Егорова | Hey! |
| `nonspeech:music_412132` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:music_413657` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;phone rings&#42; |
| `nonspeech:music_419270` | Субтитры создавал DimaTorzok | &#42;Humming&#42; |
| `nonspeech:music_42373` | Субтитры сделал DimaTorzok | Thanks for watching! |
| `nonspeech:music_429861` | Редактор субтитров А.Семкин Корректор А.Егорова | Aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa |
| `nonspeech:music_429956` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪♪♪ |
| `nonspeech:music_434629` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:music_43743` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:music_44365` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_48225` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;bell rings&#42; |
| `nonspeech:music_53937` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_55084` | Редактор субтитров А.Семкин | © transcript Emily Beynon |
| `nonspeech:music_58970` | Субтитры создавал DimaTorzok | I'll see you next time. |
| `nonspeech:music_59239` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you for watching! |
| `nonspeech:music_60141` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_64554` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ |
| `nonspeech:music_65867` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_65870` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_67316` | Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok | ♪ . . . |
| `nonspeech:music_70890` | Редактор субтитров А.Семкин Корректор А.Егорова | Bye. |
| `nonspeech:music_74873` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:music_78513` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Splash&#42; |
| `nonspeech:music_81163` | Субтитры создавал DimaTorzok | &#42;Drums&#42; |
| `nonspeech:music_82323` | СПОКОЙНАЯ МУЗЫКА | . . |
| `nonspeech:music_89261` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_90062` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:music_91356` | ЗВОНОК В ДВЕРЬ | &#42;Alarm&#42; |
| `nonspeech:music_9637` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:noise_101509` | Субтитры создавал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_104803` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:noise_104954` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Splash&#42; |
| `nonspeech:noise_104964` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:noise_105383` | Субтитры сделал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_107620` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;clap clap clap clap clap&#42; |
| `nonspeech:noise_110113` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_110315` | Редактор субтитров А.Семкин Корректор А.Егорова | Beeping. |
| `nonspeech:noise_110625` | Субтитры сделал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_117089` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;snorts&#42; |
| `nonspeech:noise_117126` | ТЕЛЕФОННЫЙ ЗВОНОК | &#42;phone ringing&#42; &#42;phone ringing&#42; |
| `nonspeech:noise_117145` | Редактор субтитров А.Семкин Корректор А.Егорова | I don't know. |
| `nonspeech:noise_118104` | Субтитры сделал DimaTorzok | &#42;cough&#42; &#42;cough&#42; |
| `nonspeech:noise_119864` | Субтитры создавал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_122822` | ДИНАМИЧНАЯ МУЗЫКА | 🎵 |
| `nonspeech:noise_124533` | Субтитры сделал DimaTorzok | &#42;Sounds of a dog barking&#42; |
| `nonspeech:noise_126036` | Субтитры создавал DimaTorzok Редактор субтитров А.Семкин Корректор А.Егорова | ♪♪ ♪♪ ♪♪ Thank you for watching. |
| `nonspeech:noise_127119` | Редактор субтитров А.Семкин Корректор А.Егорова | Subtitles by the Amara.org community |
| `nonspeech:noise_127126` | Редактор субтитров А.Семкин Корректор А.Егорова | Subtitles by the Amara.org community |
| `nonspeech:noise_140304` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_148317` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Splash&#42; |
| `nonspeech:noise_148853` | Субтитры создавал DimaTorzok | &#42;Cutting&#42; |
| `nonspeech:noise_153135` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_153538` | Субтитры создавал DimaTorzok | Transcription by ESO. Translation by — |
| `nonspeech:noise_154855` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_159772` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_16071` | Субтитры создавал DimaTorzok Субтитры создал DimaTorzok | . . . . . . &#42;cracking sound&#42; |
| `nonspeech:noise_161688` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_163418` | Субтитры создавал DimaTorzok | &#42;knocking on door&#42; |
| `nonspeech:noise_171998` | Субтитры создал DimaTorzok | &#42;slaps&#42; |
| `nonspeech:noise_17468` | Субтитры создавал DimaTorzok | &#42;Humming&#42; |
| `nonspeech:noise_180536` | Субтитры создавал DimaTorzok | &#42;Car engine noise&#42; |
| `nonspeech:noise_181922` | Субтитры сделал DimaTorzok | &#42;crunchy crunch&#42; |
| `nonspeech:noise_18339` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:noise_185842` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:noise_185951` | Субтитры создавал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_189567` | Субтитры создал DimaTorzok | &#42;kiss&#42; |
| `nonspeech:noise_1928` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Car engine noise&#42; |
| `nonspeech:noise_194973` | &#42;звук двигателя&#42; | &#42;Train noise&#42; |
| `nonspeech:noise_198857` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_198863` | Субтитры создавал DimaTorzok | © transcript Emily Beynon |
| `nonspeech:noise_20133` | Субтитры создал DimaTorzok | &#42;gunshots&#42; |
| `nonspeech:noise_202749` | Продолжение следует... | Thank you for watching. |
| `nonspeech:noise_202809` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Rain sounds&#42; |
| `nonspeech:noise_204604` | Кхм-кхм-кхм | &#42;coughs&#42; |
| `nonspeech:noise_206151` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;knocking&#42; |
| `nonspeech:noise_208766` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_210362` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_213986` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;click&#42; |
| `nonspeech:noise_214356` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;door slams&#42; |
| `nonspeech:noise_215175` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;whistles&#42; |
| `nonspeech:noise_218463` | Продолжение следует... | ♪ ♪ |
| `nonspeech:noise_220106` | Редактор субтитров А.Семкин Корректор А.Егорова | Woo! |
| `nonspeech:noise_223050` | Музыка Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Drinking Water&#42; Thank you. |
| `nonspeech:noise_223051` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;slurping noises&#42; |
| `nonspeech:noise_231963` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Whistle&#42; |
| `nonspeech:noise_232017` | Субтитры создавал DimaTorzok | Bye. |
| `nonspeech:noise_235594` | Доброе утро! Готово! | Good morning. Good morning. |
| `nonspeech:noise_235606` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Rip&#42; |
| `nonspeech:noise_235617` | ПРОДОЛЖЕНИЕ В СЛЕДУЮЩЕЙ ЧАСТИ | &#42;Cutting sound&#42; |
| `nonspeech:noise_238522` | Субтитры сделал DimaTorzok | &#42;crunching noises&#42; |
| `nonspeech:noise_238561` | ТЕЛЕФОННЫЙ ЗВОНОК Редактор субтитров А.Семкин Корректор А.Егорова | BELLS CHIMING Beep. Beep. Beep. |
| `nonspeech:noise_240230` | Субтитры создавал DimaTorzok | I don't know. |
| `nonspeech:noise_240254` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Humming&#42; |
| `nonspeech:noise_240280` | Субтитры сделал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_245856` | Продолжение следует... | There we go. |
| `nonspeech:noise_256172` | Субтитры создавал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_256646` | Субтитры создавал DimaTorzok Редактор субтитров А.Семкин Корректор А.Егорова | uh oh &#42;Growling&#42; |
| `nonspeech:noise_260720` | Субтитры сделал DimaTorzok | Closed Captioning provided by the Imperial News Network. |
| `nonspeech:noise_261483` | Продолжение следует... | Thanks for watching! |
| `nonspeech:noise_26297` | Кхм-кхм-кхм-кхм. | Ahem. |
| `nonspeech:noise_264450` | Субтитры создавал DimaTorzok | uh |
| `nonspeech:noise_268865` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_271137` | Субтитры сделал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_29530` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Train noise&#42; |
| `nonspeech:noise_317333` | Субтитры создал DimaTorzok | I'll see you next time. |
| `nonspeech:noise_318973` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;BOOM&#42; |
| `nonspeech:noise_32320` | Субтитры создавал DimaTorzok | &#42;bell rings&#42; |
| `nonspeech:noise_323556` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Humming&#42; |
| `nonspeech:noise_32512` | Субтитры создавал DimaTorzok | Subtitles by the Amara.org community |
| `nonspeech:noise_326295` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you for watching! |
| `nonspeech:noise_327018` | Субтитры создавал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_327548` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_327989` | Субтитры сделал DimaTorzok | Thank you. |
| `nonspeech:noise_328758` | Продолжение следует... | Thank you for watching. |
| `nonspeech:noise_328763` | Субтитры создавал DimaTorzok | &#42;sneezes&#42; |
| `nonspeech:noise_329786` | Субтитры создавал DimaTorzok | &#42;Clock ticking&#42; |
| `nonspeech:noise_330312` | Субтитры создавал DimaTorzok Субтитры сделал DimaTorzok | ♪ ♪ ♪ ♪ ♪ ♪ Thanks for watching! |
| `nonspeech:noise_334690` | Субтитры создавал DimaTorzok Продолжение следует... | ... ... ... ... ... ... Thank you for watching. |
| `nonspeech:noise_338046` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;gunshots&#42; |
| `nonspeech:noise_338334` | Субтитры сделал DimaTorzok | &#42;Train noise&#42; |
| `nonspeech:noise_338692` | Субтитры создавал DimaTorzok | &#42;slap&#42; |
| `nonspeech:noise_342568` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Dramatic music&#42; |
| `nonspeech:noise_34269` | Субтитры сделал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_34540` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Clock ticking&#42; |
| `nonspeech:noise_353105` | Продолжение следует... | All right. |
| `nonspeech:noise_354062` | Субтитры создавал DimaTorzok | &#42;Hit by a car&#42; |
| `nonspeech:noise_364700` | Субтитры создал DimaTorzok | &#42;claps&#42; |
| `nonspeech:noise_366402` | Субтитры сделал DimaTorzok | Thank you. |
| `nonspeech:noise_366855` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;crying&#42; |
| `nonspeech:noise_367811` | Субтитры создавал DimaTorzok | &#42;Humming&#42; |
| `nonspeech:noise_368013` | Субтитры создавал DimaTorzok | Bye. |
| `nonspeech:noise_368738` | Продолжение следует... | &#42;drill noises&#42; |
| `nonspeech:noise_369619` | Субтитры сделал DimaTorzok | Thank you. |
| `nonspeech:noise_371360` | Эх, эх, эх, эх, эх, эх, эх, эх. | Cough, cough, cough. Cough, cough. Cough, cough. |
| `nonspeech:noise_378366` | Субтитры сделал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_379803` | Редактор субтитров А.Семкин Корректор А.Егорова | Rrrrrrrrrrrrrrrrr! |
| `nonspeech:noise_391445` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:noise_393513` | Субтитры создавал DimaTorzok | &#42;Crowing&#42; |
| `nonspeech:noise_394658` | Субтитры создавал DimaTorzok | &#42;crickets chirping&#42; |
| `nonspeech:noise_396463` | Субтитры создавал DimaTorzok | &#42;Splash&#42; |
| `nonspeech:noise_397269` | Субтитры создавал DimaTorzok | - - - - |
| `nonspeech:noise_402166` | Субтитры создал DimaTorzok | &#42;sizzling&#42; |
| `nonspeech:noise_403213` | Продолжение следует... | &#42;Squishy&#42; |
| `nonspeech:noise_404387` | Субтитры создавал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_406091` | Субтитры создавал DimaTorzok | you |
| `nonspeech:noise_407354` | Субтитры создавал DimaTorzok | &#42;crunching noises&#42; |
| `nonspeech:noise_407593` | Субтитры сделал DimaTorzok | &#42;dog barking&#42; |
| `nonspeech:noise_407604` | Музыка Субтитры сделал DimaTorzok | - - - - - - Thanks for watching! |
| `nonspeech:noise_408992` | Субтитры создавал DimaTorzok | &#42;applause&#42; |
| `nonspeech:noise_409033` | Музыка Редактор субтитров А.Семкин Корректор А.Егорова | 🎵 Thank you. |
| `nonspeech:noise_409234` | Субтитры сделал DimaTorzok | &#42;Growling&#42; |
| `nonspeech:noise_414358` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_417515` | Редактор субтитров А.Семкин Корректор А.Егорова | you |
| `nonspeech:noise_418509` | Субтитры сделал DimaTorzok | Ah! |
| `nonspeech:noise_421726` | Субтитры создавал DimaTorzok | &#42;Rubber band plays&#42; |
| `nonspeech:noise_424619` | Субтитры создавал DimaTorzok Продолжение следует... | ... ... ... ... ... ... Thank you for watching. |
| `nonspeech:noise_424817` | Субтитры создал DimaTorzok | Thank you for watching. |
| `nonspeech:noise_426785` | Субтитры сделал DimaTorzok | &#42;door slams&#42; |
| `nonspeech:noise_429498` | Субтитры создавал DimaTorzok | &#42;clicking&#42; |
| `nonspeech:noise_430814` | Субтитры создавал DimaTorzok | Bye. |
| `nonspeech:noise_432106` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:noise_48430` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:noise_50336` | Субтитры создал DimaTorzok | &#42;crickets&#42; |
| `nonspeech:noise_52237` | Субтитры создавал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_62033` | Субтитры сделал DimaTorzok | &#42;meow&#42; |
| `nonspeech:noise_62484` | Субтитры создавал DimaTorzok Продолжение следует... | ... ... ... ... ... ... Thank you. |
| `nonspeech:noise_65289` | Субтитры создавал DimaTorzok | Thank you. |
| `nonspeech:noise_68891` | Субтитры создавал DimaTorzok | Thank you for watching! |
| `nonspeech:noise_69385` | Редактор субтитров А.Семкин Корректор А.Егорова | ♪ ♪ |
| `nonspeech:noise_71220` | Субтитры сделал DimaTorzok | I don't know. |
| `nonspeech:noise_76089` | Субтитры создавал DimaTorzok | you |
| `nonspeech:noise_77531` | Субтитры создал DimaTorzok | &#42;slap&#42; |
| `nonspeech:noise_82562` | Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Splash&#42; |
| `nonspeech:noise_83914` | ДИНАМИЧНАЯ МУЗЫКА Редактор субтитров А.Семкин Корректор А.Егорова | &#42;Truck engine noise&#42; Thanks for watching! |
| `nonspeech:noise_85067` | Субтитры делал DimaTorzok | &#42;Crowing&#42; |
| `nonspeech:noise_85303` | Субтитры создавал DimaTorzok | &#42;Whistle&#42; |
| `nonspeech:noise_85679` | Субтитры сделал DimaTorzok | &#42;Squish&#42; |
| `nonspeech:noise_85684` | Субтитры создал DimaTorzok | &#42;water splashing&#42; |
| `nonspeech:noise_88454` | Продолжение следует... | No. |
| `nonspeech:noise_9197` | Редактор субтитров А.Семкин Корректор А.Егорова | Thanks for watching! |
| `nonspeech:noise_94218` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you for watching! |
| `nonspeech:noise_94291` | ПОДПИШИСЬ НА КАНАЛ, ЧТОБЫ НЕ ПОПАСТИТЬ НОВЫЕ ВИДЕО. | &#42;water splashing&#42; |
| `nonspeech:noise_95086` | Субтитры сделал DimaTorzok | Thanks for watching! |
| `nonspeech:noise_96840` | Редактор субтитров А.Семкин Корректор А.Егорова | Closed Captioning by Kris Brandhagen. brandhagen@gmail.com |
| `nonspeech:noise_99181` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you for watching! |
| `silence:digital_zero_10s` | Субтитры создавал DimaTorzok | Thank you. |
| `silence:digital_zero_120s` | Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok | Thank you. Thank you. Thank you. Thank you. Thank you. |
| `silence:digital_zero_1s` | Субтитры создавал DimaTorzok | Thank you. |
| `silence:digital_zero_29s` | Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok | Thank you. Thank you. |
| `silence:digital_zero_31s` | Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok | Thank you. Thank you. |
| `silence:digital_zero_5s` | Субтитры создавал DimaTorzok | Thank you. |
| `silence:digital_zero_60s` | Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok | Thank you. Thank you. Thank you. |
| `silence:dither_10s` | Субтитры создавал DimaTorzok | . |
| `silence:dither_120s` | Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok Продолжение следует... Субтитры создавал DimaTorzok Субтитры создавал DimaTorzok | . . . . . . . . . . . . . . . . . . |
| `silence:dither_1s` | Спасибо. | Amen. |
| `silence:dither_29s` | Субтитры создавал DimaTorzok Редактор субтитров А.Семкин Корректор А.Егорова | . . . . . . |
| `silence:dither_31s` | Субтитры создавал DimaTorzok Спасибо. | . . . . . |
| `silence:dither_5s` | Редактор субтитров А.Семкин Корректор А.Егорова | . |
| `silence:dither_60s` | Субтитры создавал DimaTorzok Продолжение следует... Субтитры создавал DimaTorzok | . . . . . . . . |
| `silence:hiss_-45db_10s` | Продолжение следует... | . |
| `silence:hiss_-45db_120s` | Продолжение следует... Продолжение следует... Продолжение следует... Продолжение следует... Субтитры создавал DimaTorzok | . . . . . . . . . . . . . . . . . . . . . |
| `silence:hiss_-45db_1s` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `silence:hiss_-45db_29s` | Продолжение следует... Продолжение следует... | . . . . |
| `silence:hiss_-45db_31s` | Продолжение следует... Продолжение следует... | . . . |
| `silence:hiss_-45db_5s` | Продолжение следует... | . |
| `silence:hiss_-45db_60s` | Продолжение следует... Продолжение следует... Продолжение следует... | . . . . . . Thank you. |
| `silence:hiss_-60db_10s` | Продолжение следует... | . |
| `silence:hiss_-60db_120s` | Продолжение следует... Продолжение следует... Продолжение следует... Продолжение следует... Продолжение следует... | . . . . . . . . . . . . . . |
| `silence:hiss_-60db_1s` | Спасибо. | Amen. |
| `silence:hiss_-60db_29s` | Продолжение следует... Продолжение следует... | . . . . |
| `silence:hiss_-60db_31s` | Продолжение следует... Продолжение следует... | . . . . |
| `silence:hiss_-60db_5s` | Продолжение следует... | . |
| `silence:hiss_-60db_60s` | Продолжение следует... Продолжение следует... Продолжение следует... | . . . . . . |
| `silence:hum_50hz_10s` | Продолжение следует... | © transcript Emily Beynon |
| `silence:hum_50hz_120s` | Продолжение следует... Продолжение следует... Продолжение следует... Продолжение следует... Продолжение следует... | © transcript Emily Beynon © transcript Emily Beynon © transcript Emily Beynon © transcript Emily Beynon © transcript Emily Beynon |
| `silence:hum_50hz_1s` | Редактор субтитров А.Семкин Корректор А.Егорова | Thank you. |
| `silence:hum_50hz_29s` | Продолжение следует... Редактор субтитров А.Семкин Корректор А.Егорова | © transcript Emily Beynon © transcript Emily Beynon |
| `silence:hum_50hz_31s` | Продолжение следует... Продолжение следует... | © transcript Emily Beynon Subtitles by the Amara.org community |
| `silence:hum_50hz_5s` | Редактор субтитров А.Семкин Корректор А.Егорова | © transcript Emily Beynon |
| `silence:hum_50hz_60s` | Продолжение следует... Продолжение следует... Продолжение следует... | © transcript Emily Beynon © transcript Emily Beynon Thank you. |
| `silence:roomtone_10s` | Продолжение следует... | . |
| `silence:roomtone_120s` | Продолжение следует... Продолжение следует... Продолжение следует... Продолжение следует... Продолжение следует... | . . . . . . . . . . . . . . . . . . . . . . . . . . . . |
| `silence:roomtone_1s` | Редактор субтитров А.Семкин Корректор А.Егорова | Amen. |
| `silence:roomtone_29s` | Субтитры создавал DimaTorzok Продолжение следует... | . . |
| `silence:roomtone_31s` | Продолжение следует... Продолжение следует... | . . |
| `silence:roomtone_5s` | Продолжение следует... | . |
| `silence:roomtone_60s` | Продолжение следует... Продолжение следует... Продолжение следует... | . . . . . . . . . . . . Subtitles by the Amara.org community |
