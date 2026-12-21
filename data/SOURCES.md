# Аудио и эталоны

В [ru.json](ru.json) поле `source_file` отсылает к URL и SHA-256 в `sources`. В [en.jsonl](en.jsonl) указаны корпус, раздел, идентификатор и номер окна. В обоих файлах `file` задаёт путь от папки `data`, `audio_sha256` проверяет содержимое файла. Одна длинная запись может занимать несколько строк. В таблице посчитаны записи.

| Набор и авторы | Русская серия | Английская серия | Дополнительные тесты | Условия |
| --- | ---: | ---: | ---: | --- |
| [Golos](https://www.isca-archive.org/interspeech_2021/karpov21_interspeech.html), SberDevices, Н. Карпов, А. Денисенко, Ф. Минкин. [Crowd](https://huggingface.co/datasets/bond005/sberdevices_golos_10h_crowd) и [Farfield](https://huggingface.co/datasets/bond005/sberdevices_golos_100h_farfield) | 408 + 630 | | | [Лицензия Golos](../licenses/Golos.pdf) |
| [OpenSTT](https://github.com/snakers4/open_stt#license), команда Open STT, `asr_calls_2_val` | 779 | | | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), коммерческое использование по согласованию с авторами |
| [Whisper-Hallucination][wh], Scicom. Тишина и фон, шумы и музыка из [FSD50K](https://huggingface.co/datasets/Fhrozen/FSD50k), E. Fonseca и соавт. | 42 + 300 | те же 342 | | [CC BY 4.0][by] для набора. Права на каждый звук указаны отдельно |
| [LibriSpeech](https://www.openslr.org/12), V. Panayotov и соавт., test-clean и test-other | | 225 | 50 | [CC BY 4.0][by] |
| [AMI Meeting Corpus](https://groups.inf.ed.ac.uk/ami/corpus/license.shtml), AMI Consortium. [SDM](https://huggingface.co/datasets/edinburghcstr/ami) и `wild` из [Whisper-Hallucination][wh] | | 545 | 50 | [CC BY 4.0][by] |
| [Earnings22](https://github.com/revdotcom/speech-datasets/tree/main/earnings22), Rev, [разбиение на фрагменты](https://huggingface.co/datasets/distil-whisper/earnings22). Отдельно примеры HALAS | | 211 | 42 | [CC BY-SA 4.0][sa] |
| [Whisper-Hallucination][wh], Scicom. Синтетические повторы и музыка Free Music Archive | | | 120 + 40 | [CC BY 4.0][by] |
| [Whisper-Hallucination][wh], `genuine_isolated`, авторы Wikimedia Commons | | | 54 | 35 под [CC0](https://creativecommons.org/publicdomain/zero/1.0/), 19 под [CC BY-SA 4.0][sa] |
| Всего | 2 159 | 1 323 | 356 | |

В двух языковых сериях используются одни и те же 342 файла с пустым эталоном. Всего в архиве 3 496 аудиофайлов. Для английских фрагментов, кроме общих 342, в WAV сохранён вход модели, моно PCM 16 бит, 16 кГц. Для AMI SDM приведены границы отрывка в исходной записи. Для музыки Free Music Archive и отдельных реплик имена авторов, ссылки и лицензии указаны в `en.jsonl` в полях `artist` или `author`, `source_url` и `license`. Условия CC BY-SA распространяются и на соответствующие фрагменты.

Для 300 записей FSD50K атрибуция взята из [метаданных авторов](https://huggingface.co/datasets/Fhrozen/FSD50k/blob/ccf1acaff12f3f4a4c10052dddafbb6d22152c9b/metadata/eval_clips_info_FSD50K.json). В поле «original» файла [ru.json](ru.json) указаны название, автор, страница Freesound и лицензия. В выборке 148 звуков под [CC0](https://creativecommons.org/publicdomain/zero/1.0/), 110 под [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), 33 под [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/) и 9 под [Sampling Plus 1.0](https://creativecommons.org/licenses/sampling%2B/1.0/). Последние две лицензии ограничивают распространение целых записей в коммерческих целях. Эти FLAC взяты из Whisper-Hallucination без дальнейших изменений.

[wh]: https://huggingface.co/datasets/Scicom-intl/Whisper-Hallucination/blob/8126be4a4b83afefeef9394ff1312b635a499d82/README.md#provenance-and-licensing
[by]: https://creativecommons.org/licenses/by/4.0/
[sa]: https://creativecommons.org/licenses/by-sa/4.0/
