# Лабораторная работа №3. Нечёткая приоритезация IT-инцидентов

Казанов Амир, Б24-507. Общая конфигурация из методички; N=12 в списке группы не используется как параметр модели.

## Цель и модель

Сугено нулевого порядка: каждое правило выдаёт константу z. Входы: Impact ∈ [0;100], Urgency ∈ [0;10]; выход Priority ∈ [0;100]. Для каждого входа используются термы Low, Medium, High.

В исследуемой конфигурации 7 правил. В конфигурации методички R5 и R6 содержат по две конъюнктивные ветви, объединённые ИЛИ; у каждого такого правила один итоговый вес.

| Правило | Условие | Заключение z |
| --- | --- | --- |
| R1 | (impact.Low И urgency.Low) | 0.000 |
| R2 | (impact.Low И urgency.Medium) | 25.000 |
| R3 | (impact.Medium И urgency.Low) | 30.000 |
| R4 | (impact.Medium И urgency.Medium) | 50.000 |
| R5 | ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) | 57.000 |
| R6 | ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) | 82.000 |
| R7 | (impact.High И urgency.High) | 100.000 |

WA = Σ(alpha·z)/Σalpha. RMS = sqrt(Σ(alpha·z²)/Σalpha). WA — стандартный выход Сугено; RMS дополнительно вычисляется по требованию методички. При неотрицательных z выполняется RMS ≥ WA: RMS² − WA² — взвешенная дисперсия заключений. Вклад RMS в протоколе — вклад в RMS²; после их суммирования извлекается один квадратный корень.

Все расчёты выполняются без промежуточного округления. В тексте три знака после запятой; в JSON сохранены значения float. Активность и сортировка определяются до округления. Для базовых гладких функций все семь правил могут быть активны, даже если отображается 0.000. При отсутствии активных правил выводится отказ от расчёта. При равных приоритетах сохраняется входной порядок.

## Исходные данные и обоснования

Далее приведены учебные предположения о сервисах, а не измеренные показатели реальной организации. Impact = affected_users / total_users · 100%. Срочность выбирается независимо от масштаба.

| ID | Инцидент | Всего | Затронуто | Impact | Urgency | Обоснование |
| --- | --- | --- | --- | --- | --- | --- |
| INC-001 | Некорректное отображение внутреннего информационного портала | 2000 | 1200 | 60.000 | 2.000 | Ошибка оформления видна многим, но содержание доступно; достаточно переключить тему. Исправление может подождать. |
| INC-002 | Сбои печати в одном подразделении | 80 | 20 | 25.000 | 4.000 | Из 80 пользователей сервиса печати подразделения затронуты 20. Можно печатать на соседнем этаже, основной процесс сохраняется. |
| INC-003 | Задержка формирования аналитических отчётов | 150 | 90 | 60.000 | 6.000 | Отчёты нужны 150 аналитикам, 90 ожидают результат. Можно использовать вчерашние данные, но подготовка решений существенно затруднена. |
| INC-004 | Снижение производительности CRM-системы | 600 | 300 | 50.000 | 7.000 | 300 из 600 операторов медленно обслуживают клиентов. Полноценного обходного решения нет, очередь растёт. |
| INC-005 | Недоступность VPN для части удалённых сотрудников | 400 | 80 | 20.000 | 8.000 | У 80 из 400 удалённых сотрудников нет доступа к рабочим системам. Альтернативного защищённого канала нет; срочность высока при небольшом масштабе. |
| INC-006 | Недоступность кадрового портала | 1800 | 180 | 10.000 | 3.000 | Сбой касается 180 сотрудников филиала. До ближайшего кадрового срока несколько дней, заявки можно отправить по почте. |
| INC-007 | Нарушение работы модуля ERP | 250 | 100 | 40.000 | 9.000 | У 100 из 250 пользователей ERP остановлена отгрузка. Срок отправки сегодня, заменить модуль вручную невозможно. |
| INC-008 | Задержки доставки корпоративной электронной почты | 2000 | 1600 | 80.000 | 5.000 | Задержки у 1600 из 2000 пользователей. Есть корпоративный мессенджер, но внешний обмен документами существенно замедлен. |
| INC-009 | Нарушения работы системы аутентификации | 2000 | 700 | 35.000 | 9.000 | 700 из 2000 пользователей не могут войти; среди них сотрудники критических служб. Обход входа недопустим, рабочие операции остановлены. |
| INC-010 | Полная недоступность критически важного сервиса организации | 1200 | 1200 | 100.000 | 10.000 | Сервис недоступен всем 1200 активным пользователям; основной процесс организации остановлен, обходного пути нет. |

## Функции принадлежности

| Переменная | Терм | Тип | Параметры |
| --- | --- | --- | --- |
| impact | Low | sigmoid | a=-0.12, c=25 |
| impact | Medium | gaussian | c=50, sigma=18 |
| impact | High | sigmoid | a=0.12, c=75 |
| urgency | Low | sigmoid | a=-1.2, c=3 |
| urgency | Medium | bell | a=2, b=2, c=5 |
| urgency | High | sigmoid | a=1.2, c=7 |

![Базовые функции принадлежности](memberships.png)

## Сравнение результатов

| ID | baseline WA | baseline RMS | product WA | product RMS | alternative WA | alternative RMS | sensitivity WA | sensitivity RMS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| INC-001 | 41.336 | 45.205 | 37.134 | 39.455 | 41.336 | 45.205 | 41.206 | 45.160 |
| INC-002 | 30.324 | 35.496 | 32.242 | 36.345 | 29.736 | 34.971 | 31.560 | 36.666 |
| INC-003 | 59.935 | 63.154 | 58.949 | 61.181 | 59.337 | 62.440 | 60.601 | 63.867 |
| INC-004 | 64.626 | 67.490 | 65.531 | 67.867 | 64.626 | 67.490 | 65.393 | 68.242 |
| INC-005 | 56.717 | 59.136 | 58.236 | 60.615 | 55.648 | 57.971 | 57.999 | 60.412 |
| INC-006 | 17.241 | 24.047 | 15.351 | 21.549 | 16.786 | 23.577 | 19.131 | 26.104 |
| INC-007 | 74.394 | 76.074 | 76.804 | 77.722 | 74.776 | 76.382 | 74.078 | 75.747 |
| INC-008 | 70.603 | 73.172 | 72.773 | 74.612 | 71.541 | 74.054 | 70.198 | 72.900 |
| INC-009 | 71.699 | 73.589 | 74.076 | 75.283 | 72.524 | 74.298 | 71.512 | 73.348 |
| INC-010 | 98.447 | 98.761 | 99.146 | 99.226 | 98.160 | 98.525 | 97.996 | 98.374 |

![Приоритеты во всех экспериментах](priorities.png)

## Эксперимент 1. Выбор операций

Сравниваются min/max и произведение/вероятностная сумма на одинаковых данных. Произведение не превосходит минимума, а вероятностная сумма не меньше максимума. Однако ветви R5/R6 при смене пары сначала получают другие значения И; поэтому итоговую активацию этих правил нельзя предсказать только по свойству ИЛИ. WA и RMS зависят от относительных, нормированных весов, поэтому общий знак изменения приоритета не фиксирован.

Таблица изменений степеней активации (product − baseline):

| ID | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| INC-001 | -0.003 | -0.012 | -0.110 | -0.024 | -0.033 | -0.116 | -0.002 |
| INC-002 | -0.116 | -0.029 | -0.143 | -0.022 | -0.013 | -0.014 | -0.002 |
| INC-003 | -0.014 | -0.001 | -0.004 | -0.050 | -0.019 | +0.074 | -0.109 |
| INC-004 | -0.008 | -0.024 | +0.000 | +0.000 | -0.023 | +0.012 | -0.024 |
| INC-005 | -0.001 | -0.058 | -0.002 | -0.124 | -0.149 | -0.058 | -0.000 |
| INC-006 | -0.071 | -0.071 | -0.042 | -0.042 | -0.001 | -0.007 | -0.000 |
| INC-007 | -0.001 | -0.050 | -0.000 | -0.008 | -0.012 | -0.071 | -0.001 |
| INC-008 | -0.001 | +0.000 | -0.062 | +0.000 | -0.029 | +0.007 | -0.029 |
| INC-009 | -0.001 | -0.045 | -0.000 | -0.017 | -0.019 | -0.059 | -0.001 |
| INC-010 | -0.000 | -0.000 | -0.000 | -0.021 | +0.000 | +0.019 | -0.025 |

## Эксперимент 2. Тип функции

Меняется только Impact.Medium: gaussian ↔ bell. Центр сохраняется. Для гауссовой функции FWHM = 2·sigma·sqrt(2·ln 2), для bell — 2·a. Поэтому a = sigma·sqrt(2·ln 2); при исходной gaussian sigma=18 получаем a≈21.193, b=2. Совпадение центра и ширины на половине высоты не означает совпадения формы: bell с b=2 имеет более плоскую вершину и более тяжёлые дальние хвосты. Изменяются веса правил с Impact.Medium (R3, R4, R6), затем нормировка меняет доли всех правил.

Параметры альтернативы: `{"type": "bell", "a": 21.193380405278543, "b": 2, "c": 50}`.

![Замена типа функции](alternative.png)

## Эксперимент 3. Чувствительность

Одновременно изменены три функции: Impact.Low.c на +2 п.п.; ширина Impact.Medium на +10%; Urgency.High.c на −0.3. Все остальные параметры и данные сохранены. Убывающий Low сдвигается вправо: принадлежность Low на тех же входах увеличивается; Medium становится шире; High по срочности начинает активироваться раньше. Из-за нормировки направление изменения итогового приоритета определяется всей базой правил. Это учебный анализ настроек, не оценка статистической значимости.

![Три изменённые функции](sensitivity.png)

## Изменения приоритетов и порядка обработки

### Эксперимент 1: произведение/вероятностная сумма

WA: максимальное абсолютное изменение 4.202; изменили место 0 из 10 инцидентов.

RMS: максимальное абсолютное изменение 5.750; изменили место 0 из 10 инцидентов.

| ID | Метод | До | После | Разница | Место до | Место после |
| --- | --- | --- | --- | --- | --- | --- |
| INC-001 | WA | 41.336 | 37.134 | -4.202 | 8 | 8 |
| INC-002 | WA | 30.324 | 32.242 | +1.918 | 9 | 9 |
| INC-003 | WA | 59.935 | 58.949 | -0.986 | 6 | 6 |
| INC-004 | WA | 64.626 | 65.531 | +0.904 | 5 | 5 |
| INC-005 | WA | 56.717 | 58.236 | +1.519 | 7 | 7 |
| INC-006 | WA | 17.241 | 15.351 | -1.889 | 10 | 10 |
| INC-007 | WA | 74.394 | 76.804 | +2.410 | 2 | 2 |
| INC-008 | WA | 70.603 | 72.773 | +2.170 | 4 | 4 |
| INC-009 | WA | 71.699 | 74.076 | +2.377 | 3 | 3 |
| INC-010 | WA | 98.447 | 99.146 | +0.698 | 1 | 1 |
| INC-001 | RMS | 45.205 | 39.455 | -5.750 | 8 | 8 |
| INC-002 | RMS | 35.496 | 36.345 | +0.848 | 9 | 9 |
| INC-003 | RMS | 63.154 | 61.181 | -1.973 | 6 | 6 |
| INC-004 | RMS | 67.490 | 67.867 | +0.377 | 5 | 5 |
| INC-005 | RMS | 59.136 | 60.615 | +1.479 | 7 | 7 |
| INC-006 | RMS | 24.047 | 21.549 | -2.498 | 10 | 10 |
| INC-007 | RMS | 76.074 | 77.722 | +1.648 | 2 | 2 |
| INC-008 | RMS | 73.172 | 74.612 | +1.441 | 4 | 4 |
| INC-009 | RMS | 73.589 | 75.283 | +1.693 | 3 | 3 |
| INC-010 | RMS | 98.761 | 99.226 | +0.465 | 1 | 1 |

### Эксперимент 2: другой тип Impact.Medium

WA: максимальное абсолютное изменение 1.069; изменили место 0 из 10 инцидентов.

RMS: максимальное абсолютное изменение 1.165; изменили место 0 из 10 инцидентов.

| ID | Метод | До | После | Разница | Место до | Место после |
| --- | --- | --- | --- | --- | --- | --- |
| INC-001 | WA | 41.336 | 41.336 | +0.000 | 8 | 8 |
| INC-002 | WA | 30.324 | 29.736 | -0.588 | 9 | 9 |
| INC-003 | WA | 59.935 | 59.337 | -0.599 | 6 | 6 |
| INC-004 | WA | 64.626 | 64.626 | +0.000 | 5 | 5 |
| INC-005 | WA | 56.717 | 55.648 | -1.069 | 7 | 7 |
| INC-006 | WA | 17.241 | 16.786 | -0.454 | 10 | 10 |
| INC-007 | WA | 74.394 | 74.776 | +0.382 | 2 | 2 |
| INC-008 | WA | 70.603 | 71.541 | +0.938 | 4 | 4 |
| INC-009 | WA | 71.699 | 72.524 | +0.825 | 3 | 3 |
| INC-010 | WA | 98.447 | 98.160 | -0.288 | 1 | 1 |
| INC-001 | RMS | 45.205 | 45.205 | +0.000 | 8 | 8 |
| INC-002 | RMS | 35.496 | 34.971 | -0.526 | 9 | 9 |
| INC-003 | RMS | 63.154 | 62.440 | -0.714 | 6 | 6 |
| INC-004 | RMS | 67.490 | 67.490 | +0.000 | 5 | 5 |
| INC-005 | RMS | 59.136 | 57.971 | -1.165 | 7 | 7 |
| INC-006 | RMS | 24.047 | 23.577 | -0.470 | 10 | 10 |
| INC-007 | RMS | 76.074 | 76.382 | +0.308 | 2 | 2 |
| INC-008 | RMS | 73.172 | 74.054 | +0.882 | 4 | 4 |
| INC-009 | RMS | 73.589 | 74.298 | +0.709 | 3 | 3 |
| INC-010 | RMS | 98.761 | 98.525 | -0.236 | 1 | 1 |

### Эксперимент 3: изменение трёх функций

WA: максимальное абсолютное изменение 1.891; изменили место 0 из 10 инцидентов.

RMS: максимальное абсолютное изменение 2.057; изменили место 0 из 10 инцидентов.

| ID | Метод | До | После | Разница | Место до | Место после |
| --- | --- | --- | --- | --- | --- | --- |
| INC-001 | WA | 41.336 | 41.206 | -0.130 | 8 | 8 |
| INC-002 | WA | 30.324 | 31.560 | +1.236 | 9 | 9 |
| INC-003 | WA | 59.935 | 60.601 | +0.666 | 6 | 6 |
| INC-004 | WA | 64.626 | 65.393 | +0.767 | 5 | 5 |
| INC-005 | WA | 56.717 | 57.999 | +1.282 | 7 | 7 |
| INC-006 | WA | 17.241 | 19.131 | +1.891 | 10 | 10 |
| INC-007 | WA | 74.394 | 74.078 | -0.317 | 2 | 2 |
| INC-008 | WA | 70.603 | 70.198 | -0.405 | 4 | 4 |
| INC-009 | WA | 71.699 | 71.512 | -0.186 | 3 | 3 |
| INC-010 | WA | 98.447 | 97.996 | -0.451 | 1 | 1 |
| INC-001 | RMS | 45.205 | 45.160 | -0.045 | 8 | 8 |
| INC-002 | RMS | 35.496 | 36.666 | +1.169 | 9 | 9 |
| INC-003 | RMS | 63.154 | 63.867 | +0.713 | 6 | 6 |
| INC-004 | RMS | 67.490 | 68.242 | +0.752 | 5 | 5 |
| INC-005 | RMS | 59.136 | 60.412 | +1.276 | 7 | 7 |
| INC-006 | RMS | 24.047 | 26.104 | +2.057 | 10 | 10 |
| INC-007 | RMS | 76.074 | 75.747 | -0.327 | 2 | 2 |
| INC-008 | RMS | 73.172 | 72.900 | -0.272 | 4 | 4 |
| INC-009 | RMS | 73.589 | 73.348 | -0.241 | 3 | 3 |
| INC-010 | RMS | 98.761 | 98.374 | -0.387 | 1 | 1 |

Изменение места означает другой порядок работы при последовательной обработке заявок. Даже при небольшом изменении численного приоритета близкие инциденты могут поменяться местами. Если в данном наборе порядок сохранился, это не доказывает устойчивость на любых входах. Эксперимент с тремя настройками оценивает их совместный эффект и не выделяет вклад каждой отдельно.

## Воспроизведение

Из корня репозитория:

```bash
python -m pip install -r lab3/requirements.txt
python lab3/lab3.py report --output lab3/reports
python -m unittest discover -s lab3 -p 'test_*.py' -v
```

Для повторного расчёта отдельного опыта используйте снимок его конфигурации, например:

```bash
python lab3/lab3.py run --config lab3/reports/configs/product.json --input lab3/reports/incidents.json
```

В папке отчёта находятся снимок входных данных, четыре конфигурации, четыре JSON-протокола с полной точностью и четыре текстовых протокола. Полный текстовый вывод также включён ниже.

## Полные протоколы

### Базовая модель: минимум/максимум

```text
Инцидент: INC-001
Impact = 60.000; Urgency = 2.000
Операции: minmax
Фаззификация:
  impact.Low = 0.015
  impact.Medium = 0.857
  impact.High = 0.142
  urgency.Low = 0.769
  urgency.Medium = 0.165
  urgency.High = 0.002
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.015; z = 0.000
  (impact.Low И urgency.Low) = 0.015
    impact.Low = 0.015
    urgency.Low = 0.769
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.012; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.015; z = 25.000
  (impact.Low И urgency.Medium) = 0.015
    impact.Low = 0.015
    urgency.Medium = 0.165
  alpha*z = 0.369; alpha*z^2 = 9.234
  Нормированный вес = 0.012; вклад WA = 0.296; вклад в RMS^2 = 7.392
R3: активно; alpha = 0.769; z = 30.000
  (impact.Medium И urgency.Low) = 0.769
    impact.Medium = 0.857
    urgency.Low = 0.769
  alpha*z = 23.056; alpha*z^2 = 691.672
  Нормированный вес = 0.615; вклад WA = 18.456; вклад в RMS^2 = 553.694
R4: активно; alpha = 0.165; z = 50.000
  (impact.Medium И urgency.Medium) = 0.165
    impact.Medium = 0.857
    urgency.Medium = 0.165
  alpha*z = 8.247; alpha*z^2 = 412.371
  Нормированный вес = 0.132; вклад WA = 6.602; вклад в RMS^2 = 330.109
R5: активно; alpha = 0.142; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.142
    (impact.Low И urgency.High) = 0.002
      impact.Low = 0.015
      urgency.High = 0.002
    (impact.High И urgency.Low) = 0.142
      impact.High = 0.142
      urgency.Low = 0.769
  alpha*z = 8.086; alpha*z^2 = 460.874
  Нормированный вес = 0.114; вклад WA = 6.473; вклад в RMS^2 = 368.937
R6: активно; alpha = 0.142; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.142
    (impact.Medium И urgency.High) = 0.002
      impact.Medium = 0.857
      urgency.High = 0.002
    (impact.High И urgency.Medium) = 0.142
      impact.High = 0.142
      urgency.Medium = 0.165
  alpha*z = 11.632; alpha*z^2 = 953.807
  Нормированный вес = 0.114; вклад WA = 9.311; вклад в RMS^2 = 763.536
R7: активно; alpha = 0.002; z = 100.000
  (impact.High И urgency.High) = 0.002
    impact.High = 0.142
    urgency.High = 0.002
  alpha*z = 0.247; alpha*z^2 = 24.726
  Нормированный вес = 0.002; вклад WA = 0.198; вклад в RMS^2 = 19.794
Сумма alpha = 1.249
Сумма alpha*z = 51.637
Сумма alpha*z^2 = 2552.684
Priority (WA) = 41.336
Priority (RMS) = 45.205

Инцидент: INC-002
Impact = 25.000; Urgency = 4.000
Операции: minmax
Фаззификация:
  impact.Low = 0.500
  impact.Medium = 0.381
  impact.High = 0.002
  urgency.Low = 0.231
  urgency.Medium = 0.941
  urgency.High = 0.027
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.231; z = 0.000
  (impact.Low И urgency.Low) = 0.231
    impact.Low = 0.500
    urgency.Low = 0.231
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.165; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.500; z = 25.000
  (impact.Low И urgency.Medium) = 0.500
    impact.Low = 0.500
    urgency.Medium = 0.941
  alpha*z = 12.500; alpha*z^2 = 312.500
  Нормированный вес = 0.357; вклад WA = 8.930; вклад в RMS^2 = 223.248
R3: активно; alpha = 0.231; z = 30.000
  (impact.Medium И urgency.Low) = 0.231
    impact.Medium = 0.381
    urgency.Low = 0.231
  alpha*z = 6.944; alpha*z^2 = 208.328
  Нормированный вес = 0.165; вклад WA = 4.961; вклад в RMS^2 = 148.828
R4: активно; alpha = 0.381; z = 50.000
  (impact.Medium И urgency.Medium) = 0.381
    impact.Medium = 0.381
    urgency.Medium = 0.941
  alpha*z = 19.059; alpha*z^2 = 952.928
  Нормированный вес = 0.272; вклад WA = 13.615; вклад в RMS^2 = 680.766
R5: активно; alpha = 0.027; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.027
    (impact.Low И urgency.High) = 0.027
      impact.Low = 0.500
      urgency.High = 0.027
    (impact.High И urgency.Low) = 0.002
      impact.High = 0.002
      urgency.Low = 0.231
  alpha*z = 1.516; alpha*z^2 = 86.414
  Нормированный вес = 0.019; вклад WA = 1.083; вклад в RMS^2 = 61.733
R6: активно; alpha = 0.027; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.027
    (impact.Medium И urgency.High) = 0.027
      impact.Medium = 0.381
      urgency.High = 0.027
    (impact.High И urgency.Medium) = 0.002
      impact.High = 0.002
      urgency.Medium = 0.941
  alpha*z = 2.181; alpha*z^2 = 178.838
  Нормированный вес = 0.019; вклад WA = 1.558; вклад в RMS^2 = 127.761
R7: активно; alpha = 0.002; z = 100.000
  (impact.High И urgency.High) = 0.002
    impact.High = 0.002
    urgency.High = 0.027
  alpha*z = 0.247; alpha*z^2 = 24.726
  Нормированный вес = 0.002; вклад WA = 0.177; вклад в RMS^2 = 17.664
Сумма alpha = 1.400
Сумма alpha*z = 42.447
Сумма alpha*z^2 = 1763.734
Priority (WA) = 30.324
Priority (RMS) = 35.496

Инцидент: INC-003
Impact = 60.000; Urgency = 6.000
Операции: minmax
Фаззификация:
  impact.Low = 0.015
  impact.Medium = 0.857
  impact.High = 0.142
  urgency.Low = 0.027
  urgency.Medium = 0.941
  urgency.High = 0.231
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.015; z = 0.000
  (impact.Low И urgency.Low) = 0.015
    impact.Low = 0.015
    urgency.Low = 0.027
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.011; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.015; z = 25.000
  (impact.Low И urgency.Medium) = 0.015
    impact.Low = 0.015
    urgency.Medium = 0.941
  alpha*z = 0.369; alpha*z^2 = 9.234
  Нормированный вес = 0.011; вклад WA = 0.281; вклад в RMS^2 = 7.032
R3: активно; alpha = 0.027; z = 30.000
  (impact.Medium И urgency.Low) = 0.027
    impact.Medium = 0.857
    urgency.Low = 0.027
  alpha*z = 0.798; alpha*z^2 = 23.937
  Нормированный вес = 0.020; вклад WA = 0.608; вклад в RMS^2 = 18.230
R4: активно; alpha = 0.857; z = 50.000
  (impact.Medium И urgency.Medium) = 0.857
    impact.Medium = 0.857
    urgency.Medium = 0.941
  alpha*z = 42.850; alpha*z^2 = 2142.492
  Нормированный вес = 0.653; вклад WA = 32.633; вклад в RMS^2 = 1631.672
R5: активно; alpha = 0.027; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.027
    (impact.Low И urgency.High) = 0.015
      impact.Low = 0.015
      urgency.High = 0.231
    (impact.High И urgency.Low) = 0.027
      impact.High = 0.142
      urgency.Low = 0.027
  alpha*z = 1.516; alpha*z^2 = 86.414
  Нормированный вес = 0.020; вклад WA = 1.155; вклад в RMS^2 = 65.811
R6: активно; alpha = 0.231; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.231
    (impact.Medium И urgency.High) = 0.231
      impact.Medium = 0.857
      urgency.High = 0.231
    (impact.High И urgency.Medium) = 0.142
      impact.High = 0.142
      urgency.Medium = 0.941
  alpha*z = 18.981; alpha*z^2 = 1556.439
  Нормированный вес = 0.176; вклад WA = 14.455; вклад в RMS^2 = 1185.348
R7: активно; alpha = 0.142; z = 100.000
  (impact.High И urgency.High) = 0.142
    impact.High = 0.142
    urgency.High = 0.231
  alpha*z = 14.185; alpha*z^2 = 1418.511
  Нормированный вес = 0.108; вклад WA = 10.803; вклад в RMS^2 = 1080.305
Сумма alpha = 1.313
Сумма alpha*z = 78.699
Сумма alpha*z^2 = 5237.027
Priority (WA) = 59.935
Priority (RMS) = 63.154

Инцидент: INC-004
Impact = 50.000; Urgency = 7.000
Операции: minmax
Фаззификация:
  impact.Low = 0.047
  impact.Medium = 1.000
  impact.High = 0.047
  urgency.Low = 0.008
  urgency.Medium = 0.500
  urgency.High = 0.500
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.008; z = 0.000
  (impact.Low И urgency.Low) = 0.008
    impact.Low = 0.047
    urgency.Low = 0.008
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.007; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.047; z = 25.000
  (impact.Low И urgency.Medium) = 0.047
    impact.Low = 0.047
    urgency.Medium = 0.500
  alpha*z = 1.186; alpha*z^2 = 29.641
  Нормированный вес = 0.041; вклад WA = 1.023; вклад в RMS^2 = 25.584
R3: активно; alpha = 0.008; z = 30.000
  (impact.Medium И urgency.Low) = 0.008
    impact.Medium = 1.000
    urgency.Low = 0.008
  alpha*z = 0.245; alpha*z^2 = 7.346
  Нормированный вес = 0.007; вклад WA = 0.211; вклад в RMS^2 = 6.341
R4: активно; alpha = 0.500; z = 50.000
  (impact.Medium И urgency.Medium) = 0.500
    impact.Medium = 1.000
    urgency.Medium = 0.500
  alpha*z = 25.000; alpha*z^2 = 1250.000
  Нормированный вес = 0.432; вклад WA = 21.578; вклад в RMS^2 = 1078.886
R5: активно; alpha = 0.047; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.047
    (impact.Low И urgency.High) = 0.047
      impact.Low = 0.047
      urgency.High = 0.500
    (impact.High И urgency.Low) = 0.008
      impact.High = 0.047
      urgency.Low = 0.008
  alpha*z = 2.703; alpha*z^2 = 154.087
  Нормированный вес = 0.041; вклад WA = 2.333; вклад в RMS^2 = 132.994
R6: активно; alpha = 0.500; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.500
    (impact.Medium И urgency.High) = 0.500
      impact.Medium = 1.000
      urgency.High = 0.500
    (impact.High И urgency.Medium) = 0.047
      impact.High = 0.047
      urgency.Medium = 0.500
  alpha*z = 41.000; alpha*z^2 = 3362.000
  Нормированный вес = 0.432; вклад WA = 35.387; вклад в RMS^2 = 2901.771
R7: активно; alpha = 0.047; z = 100.000
  (impact.High И urgency.High) = 0.047
    impact.High = 0.047
    urgency.High = 0.500
  alpha*z = 4.743; alpha*z^2 = 474.259
  Нормированный вес = 0.041; вклад WA = 4.093; вклад в RMS^2 = 409.337
Сумма alpha = 1.159
Сумма alpha*z = 74.876
Сумма alpha*z^2 = 5277.333
Priority (WA) = 64.626
Priority (RMS) = 67.490

Инцидент: INC-005
Impact = 20.000; Urgency = 8.000
Операции: minmax
Фаззификация:
  impact.Low = 0.646
  impact.Medium = 0.249
  impact.High = 0.001
  urgency.Low = 0.002
  urgency.Medium = 0.165
  urgency.High = 0.769
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.002; z = 0.000
  (impact.Low И urgency.Low) = 0.002
    impact.Low = 0.646
    urgency.Low = 0.002
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.002; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.165; z = 25.000
  (impact.Low И urgency.Medium) = 0.165
    impact.Low = 0.646
    urgency.Medium = 0.165
  alpha*z = 4.124; alpha*z^2 = 103.093
  Нормированный вес = 0.134; вклад WA = 3.349; вклад в RMS^2 = 83.733
R3: активно; alpha = 0.002; z = 30.000
  (impact.Medium И urgency.Low) = 0.002
    impact.Medium = 0.249
    urgency.Low = 0.002
  alpha*z = 0.074; alpha*z^2 = 2.225
  Нормированный вес = 0.002; вклад WA = 0.060; вклад в RMS^2 = 1.807
R4: активно; alpha = 0.165; z = 50.000
  (impact.Medium И urgency.Medium) = 0.165
    impact.Medium = 0.249
    urgency.Medium = 0.165
  alpha*z = 8.247; alpha*z^2 = 412.371
  Нормированный вес = 0.134; вклад WA = 6.699; вклад в RMS^2 = 334.932
R5: активно; alpha = 0.646; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.646
    (impact.Low И urgency.High) = 0.646
      impact.Low = 0.646
      urgency.High = 0.769
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.001
      urgency.Low = 0.002
  alpha*z = 36.802; alpha*z^2 = 2097.737
  Нормированный вес = 0.524; вклад WA = 29.891; вклад в RMS^2 = 1703.803
R6: активно; alpha = 0.249; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.249
    (impact.Medium И urgency.High) = 0.249
      impact.Medium = 0.249
      urgency.High = 0.769
    (impact.High И urgency.Medium) = 0.001
      impact.High = 0.001
      urgency.Medium = 0.165
  alpha*z = 20.447; alpha*z^2 = 1676.644
  Нормированный вес = 0.203; вклад WA = 16.607; вклад в RMS^2 = 1361.787
R7: активно; alpha = 0.001; z = 100.000
  (impact.High И urgency.High) = 0.001
    impact.High = 0.001
    urgency.High = 0.769
  alpha*z = 0.136; alpha*z^2 = 13.585
  Нормированный вес = 0.001; вклад WA = 0.110; вклад в RMS^2 = 11.034
Сумма alpha = 1.231
Сумма alpha*z = 69.830
Сумма alpha*z^2 = 4305.656
Priority (WA) = 56.717
Priority (RMS) = 59.136

Инцидент: INC-006
Impact = 10.000; Urgency = 3.000
Операции: minmax
Фаззификация:
  impact.Low = 0.858
  impact.Medium = 0.085
  impact.High = 0.000
  urgency.Low = 0.500
  urgency.Medium = 0.500
  urgency.High = 0.008
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.500; z = 0.000
  (impact.Low И urgency.Low) = 0.500
    impact.Low = 0.858
    urgency.Low = 0.500
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.422; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.500; z = 25.000
  (impact.Low И urgency.Medium) = 0.500
    impact.Low = 0.858
    urgency.Medium = 0.500
  alpha*z = 12.500; alpha*z^2 = 312.500
  Нормированный вес = 0.422; вклад WA = 10.539; вклад в RMS^2 = 263.479
R3: активно; alpha = 0.085; z = 30.000
  (impact.Medium И urgency.Low) = 0.085
    impact.Medium = 0.085
    urgency.Low = 0.500
  alpha*z = 2.540; alpha*z^2 = 76.192
  Нормированный вес = 0.071; вклад WA = 2.141; вклад в RMS^2 = 64.240
R4: активно; alpha = 0.085; z = 50.000
  (impact.Medium И urgency.Medium) = 0.085
    impact.Medium = 0.085
    urgency.Medium = 0.500
  alpha*z = 4.233; alpha*z^2 = 211.645
  Нормированный вес = 0.071; вклад WA = 3.569; вклад в RMS^2 = 178.445
R5: активно; alpha = 0.008; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.008
    (impact.Low И urgency.High) = 0.008
      impact.Low = 0.858
      urgency.High = 0.008
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.000
      urgency.Low = 0.500
  alpha*z = 0.465; alpha*z^2 = 26.520
  Нормированный вес = 0.007; вклад WA = 0.392; вклад в RMS^2 = 22.360
R6: активно; alpha = 0.008; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.008
    (impact.Medium И urgency.High) = 0.008
      impact.Medium = 0.085
      urgency.High = 0.008
    (impact.High И urgency.Medium) = 0.000
      impact.High = 0.000
      urgency.Medium = 0.500
  alpha*z = 0.669; alpha*z^2 = 54.885
  Нормированный вес = 0.007; вклад WA = 0.564; вклад в RMS^2 = 46.276
R7: активно; alpha = 0.000; z = 100.000
  (impact.High И urgency.High) = 0.000
    impact.High = 0.000
    urgency.High = 0.008
  alpha*z = 0.041; alpha*z^2 = 4.096
  Нормированный вес = 0.000; вклад WA = 0.035; вклад в RMS^2 = 3.453
Сумма alpha = 1.186
Сумма alpha*z = 20.448
Сумма alpha*z^2 = 685.838
Priority (WA) = 17.241
Priority (RMS) = 24.047

Инцидент: INC-007
Impact = 40.000; Urgency = 9.000
Операции: minmax
Фаззификация:
  impact.Low = 0.142
  impact.Medium = 0.857
  impact.High = 0.015
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.917
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.142
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.059; z = 25.000
  (impact.Low И urgency.Medium) = 0.059
    impact.Low = 0.142
    urgency.Medium = 0.059
  alpha*z = 1.471; alpha*z^2 = 36.765
  Нормированный вес = 0.052; вклад WA = 1.298; вклад в RMS^2 = 32.456
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.857
    urgency.Low = 0.001
  alpha*z = 0.022; alpha*z^2 = 0.671
  Нормированный вес = 0.001; вклад WA = 0.020; вклад в RMS^2 = 0.593
R4: активно; alpha = 0.059; z = 50.000
  (impact.Medium И urgency.Medium) = 0.059
    impact.Medium = 0.857
    urgency.Medium = 0.059
  alpha*z = 2.941; alpha*z^2 = 147.059
  Нормированный вес = 0.052; вклад WA = 2.596; вклад в RMS^2 = 129.823
R5: активно; alpha = 0.142; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.142
    (impact.Low И urgency.High) = 0.142
      impact.Low = 0.142
      urgency.High = 0.917
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.015
      urgency.Low = 0.001
  alpha*z = 8.086; alpha*z^2 = 460.874
  Нормированный вес = 0.125; вклад WA = 7.138; вклад в RMS^2 = 406.859
R6: активно; alpha = 0.857; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.857
    (impact.Medium И urgency.High) = 0.857
      impact.Medium = 0.857
      urgency.High = 0.917
    (impact.High И urgency.Medium) = 0.015
      impact.High = 0.015
      urgency.Medium = 0.059
  alpha*z = 70.274; alpha*z^2 = 5762.447
  Нормированный вес = 0.757; вклад WA = 62.038; вклад в RMS^2 = 5087.081
R7: активно; alpha = 0.015; z = 100.000
  (impact.High И urgency.High) = 0.015
    impact.High = 0.015
    urgency.High = 0.917
  alpha*z = 1.477; alpha*z^2 = 147.740
  Нормированный вес = 0.013; вклад WA = 1.304; вклад в RMS^2 = 130.425
Сумма alpha = 1.133
Сумма alpha*z = 84.271
Сумма alpha*z^2 = 6555.556
Priority (WA) = 74.394
Priority (RMS) = 76.074

Инцидент: INC-008
Impact = 80.000; Urgency = 5.000
Операции: minmax
Фаззификация:
  impact.Low = 0.001
  impact.Medium = 0.249
  impact.High = 0.646
  urgency.Low = 0.083
  urgency.Medium = 1.000
  urgency.High = 0.083
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.001
    urgency.Low = 0.083
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.001; z = 25.000
  (impact.Low И urgency.Medium) = 0.001
    impact.Low = 0.001
    urgency.Medium = 1.000
  alpha*z = 0.034; alpha*z^2 = 0.849
  Нормированный вес = 0.001; вклад WA = 0.030; вклад в RMS^2 = 0.740
R3: активно; alpha = 0.083; z = 30.000
  (impact.Medium И urgency.Low) = 0.083
    impact.Medium = 0.249
    urgency.Low = 0.083
  alpha*z = 2.495; alpha*z^2 = 74.855
  Нормированный вес = 0.072; вклад WA = 2.175; вклад в RMS^2 = 65.248
R4: активно; alpha = 0.249; z = 50.000
  (impact.Medium И urgency.Medium) = 0.249
    impact.Medium = 0.249
    urgency.Medium = 1.000
  alpha*z = 12.468; alpha*z^2 = 623.381
  Нормированный вес = 0.217; вклад WA = 10.867; вклад в RMS^2 = 543.372
R5: активно; alpha = 0.083; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.083
    (impact.Low И urgency.High) = 0.001
      impact.Low = 0.001
      urgency.High = 0.083
    (impact.High И urgency.Low) = 0.083
      impact.High = 0.646
      urgency.Low = 0.083
  alpha*z = 4.741; alpha*z^2 = 270.228
  Нормированный вес = 0.072; вклад WA = 4.132; вклад в RMS^2 = 235.546
R6: активно; alpha = 0.646; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.646
    (impact.Medium И urgency.High) = 0.083
      impact.Medium = 0.249
      urgency.High = 0.083
    (impact.High И urgency.Medium) = 0.646
      impact.High = 0.646
      urgency.Medium = 1.000
  alpha*z = 52.944; alpha*z^2 = 4341.393
  Нормированный вес = 0.563; вклад WA = 46.149; вклад в RMS^2 = 3784.194
R7: активно; alpha = 0.083; z = 100.000
  (impact.High И urgency.High) = 0.083
    impact.High = 0.646
    urgency.High = 0.083
  alpha*z = 8.317; alpha*z^2 = 831.727
  Нормированный вес = 0.072; вклад WA = 7.250; вклад в RMS^2 = 724.978
Сумма alpha = 1.147
Сумма alpha*z = 80.999
Сумма alpha*z^2 = 6142.433
Priority (WA) = 70.603
Priority (RMS) = 73.172

Инцидент: INC-009
Impact = 35.000; Urgency = 9.000
Операции: minmax
Фаззификация:
  impact.Low = 0.231
  impact.Medium = 0.707
  impact.High = 0.008
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.917
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.231
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.059; z = 25.000
  (impact.Low И urgency.Medium) = 0.059
    impact.Low = 0.231
    urgency.Medium = 0.059
  alpha*z = 1.471; alpha*z^2 = 36.765
  Нормированный вес = 0.055; вклад WA = 1.380; вклад в RMS^2 = 34.507
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.707
    urgency.Low = 0.001
  alpha*z = 0.022; alpha*z^2 = 0.671
  Нормированный вес = 0.001; вклад WA = 0.021; вклад в RMS^2 = 0.630
R4: активно; alpha = 0.059; z = 50.000
  (impact.Medium И urgency.Medium) = 0.059
    impact.Medium = 0.707
    urgency.Medium = 0.059
  alpha*z = 2.941; alpha*z^2 = 147.059
  Нормированный вес = 0.055; вклад WA = 2.761; вклад в RMS^2 = 138.028
R5: активно; alpha = 0.231; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.231
    (impact.Low И urgency.High) = 0.231
      impact.Low = 0.231
      urgency.High = 0.917
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.008
      urgency.Low = 0.001
  alpha*z = 13.194; alpha*z^2 = 752.063
  Нормированный вес = 0.217; вклад WA = 12.384; вклад в RMS^2 = 705.881
R6: активно; alpha = 0.707; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.707
    (impact.Medium И urgency.High) = 0.707
      impact.Medium = 0.707
      urgency.High = 0.917
    (impact.High И urgency.Medium) = 0.008
      impact.High = 0.008
      urgency.Medium = 0.059
  alpha*z = 57.945; alpha*z^2 = 4751.503
  Нормированный вес = 0.663; вклад WA = 54.387; вклад в RMS^2 = 4459.725
R7: активно; alpha = 0.008; z = 100.000
  (impact.High И urgency.High) = 0.008
    impact.High = 0.008
    urgency.High = 0.917
  alpha*z = 0.816; alpha*z^2 = 81.626
  Нормированный вес = 0.008; вклад WA = 0.766; вклад в RMS^2 = 76.613
Сумма alpha = 1.065
Сумма alpha*z = 76.390
Сумма alpha*z^2 = 5769.687
Priority (WA) = 71.699
Priority (RMS) = 73.589

Инцидент: INC-010
Impact = 100.000; Urgency = 10.000
Операции: minmax
Фаззификация:
  impact.Low = 0.000
  impact.Medium = 0.021
  impact.High = 0.953
  urgency.Low = 0.000
  urgency.Medium = 0.025
  urgency.High = 0.973
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.000
    urgency.Low = 0.000
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.000; z = 25.000
  (impact.Low И urgency.Medium) = 0.000
    impact.Low = 0.000
    urgency.Medium = 0.025
  alpha*z = 0.003; alpha*z^2 = 0.077
  Нормированный вес = 0.000; вклад WA = 0.003; вклад в RMS^2 = 0.077
R3: активно; alpha = 0.000; z = 30.000
  (impact.Medium И urgency.Low) = 0.000
    impact.Medium = 0.021
    urgency.Low = 0.000
  alpha*z = 0.007; alpha*z^2 = 0.202
  Нормированный вес = 0.000; вклад WA = 0.007; вклад в RMS^2 = 0.202
R4: активно; alpha = 0.021; z = 50.000
  (impact.Medium И urgency.Medium) = 0.021
    impact.Medium = 0.021
    urgency.Medium = 0.025
  alpha*z = 1.055; alpha*z^2 = 52.774
  Нормированный вес = 0.021; вклад WA = 1.056; вклад в RMS^2 = 52.809
R5: активно; alpha = 0.000; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.000
    (impact.Low И urgency.High) = 0.000
      impact.Low = 0.000
      urgency.High = 0.973
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.953
      urgency.Low = 0.000
  alpha*z = 0.013; alpha*z^2 = 0.730
  Нормированный вес = 0.000; вклад WA = 0.013; вклад в RMS^2 = 0.731
R6: активно; alpha = 0.025; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.025
    (impact.Medium И urgency.High) = 0.021
      impact.Medium = 0.021
      urgency.High = 0.973
    (impact.High И urgency.Medium) = 0.025
      impact.High = 0.953
      urgency.Medium = 0.025
  alpha*z = 2.047; alpha*z^2 = 167.838
  Нормированный вес = 0.025; вклад WA = 2.048; вклад в RMS^2 = 167.948
R7: активно; alpha = 0.953; z = 100.000
  (impact.High И urgency.High) = 0.953
    impact.High = 0.953
    urgency.High = 0.973
  alpha*z = 95.257; alpha*z^2 = 9525.741
  Нормированный вес = 0.953; вклад WA = 95.320; вклад в RMS^2 = 9532.021
Сумма alpha = 0.999
Сумма alpha*z = 98.382
Сумма alpha*z^2 = 9747.363
Priority (WA) = 98.447
Priority (RMS) = 98.761

Рейтинг по WA (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 98.447 | 98.761 |
| 2 | INC-007 | 40.000 | 9.000 | 74.394 | 76.074 |
| 3 | INC-009 | 35.000 | 9.000 | 71.699 | 73.589 |
| 4 | INC-008 | 80.000 | 5.000 | 70.603 | 73.172 |
| 5 | INC-004 | 50.000 | 7.000 | 64.626 | 67.490 |
| 6 | INC-003 | 60.000 | 6.000 | 59.935 | 63.154 |
| 7 | INC-005 | 20.000 | 8.000 | 56.717 | 59.136 |
| 8 | INC-001 | 60.000 | 2.000 | 41.336 | 45.205 |
| 9 | INC-002 | 25.000 | 4.000 | 30.324 | 35.496 |
| 10 | INC-006 | 10.000 | 3.000 | 17.241 | 24.047 |

Рейтинг по RMS (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 98.447 | 98.761 |
| 2 | INC-007 | 40.000 | 9.000 | 74.394 | 76.074 |
| 3 | INC-009 | 35.000 | 9.000 | 71.699 | 73.589 |
| 4 | INC-008 | 80.000 | 5.000 | 70.603 | 73.172 |
| 5 | INC-004 | 50.000 | 7.000 | 64.626 | 67.490 |
| 6 | INC-003 | 60.000 | 6.000 | 59.935 | 63.154 |
| 7 | INC-005 | 20.000 | 8.000 | 56.717 | 59.136 |
| 8 | INC-001 | 60.000 | 2.000 | 41.336 | 45.205 |
| 9 | INC-002 | 25.000 | 4.000 | 30.324 | 35.496 |
| 10 | INC-006 | 10.000 | 3.000 | 17.241 | 24.047 |
```

### Эксперимент 1: произведение/вероятностная сумма

```text
Инцидент: INC-001
Impact = 60.000; Urgency = 2.000
Операции: product
Фаззификация:
  impact.Low = 0.015
  impact.Medium = 0.857
  impact.High = 0.142
  urgency.Low = 0.769
  urgency.Medium = 0.165
  urgency.High = 0.002
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.011; z = 0.000
  (impact.Low И urgency.Low) = 0.011
    impact.Low = 0.015
    urgency.Low = 0.769
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.012; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.002; z = 25.000
  (impact.Low И urgency.Medium) = 0.002
    impact.Low = 0.015
    urgency.Medium = 0.165
  alpha*z = 0.061; alpha*z^2 = 1.523
  Нормированный вес = 0.003; вклад WA = 0.064; вклад в RMS^2 = 1.606
R3: активно; alpha = 0.659; z = 30.000
  (impact.Medium И urgency.Low) = 0.659
    impact.Medium = 0.857
    urgency.Low = 0.769
  alpha*z = 19.759; alpha*z^2 = 592.761
  Нормированный вес = 0.694; вклад WA = 20.828; вклад в RMS^2 = 624.852
R4: активно; alpha = 0.141; z = 50.000
  (impact.Medium И urgency.Medium) = 0.141
    impact.Medium = 0.857
    urgency.Medium = 0.165
  alpha*z = 7.068; alpha*z^2 = 353.401
  Нормированный вес = 0.149; вклад WA = 7.451; вклад в RMS^2 = 372.533
R5: активно; alpha = 0.109; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.109
    (impact.Low И urgency.High) = 0.000
      impact.Low = 0.015
      urgency.High = 0.002
    (impact.High И urgency.Low) = 0.109
      impact.High = 0.142
      urgency.Low = 0.769
  alpha*z = 6.216; alpha*z^2 = 354.299
  Нормированный вес = 0.115; вклад WA = 6.552; вклад в RMS^2 = 373.480
R6: активно; alpha = 0.025; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.025
    (impact.Medium И urgency.High) = 0.002
      impact.Medium = 0.857
      urgency.High = 0.002
    (impact.High И urgency.Medium) = 0.023
      impact.High = 0.142
      urgency.Medium = 0.165
  alpha*z = 2.088; alpha*z^2 = 171.244
  Нормированный вес = 0.027; вклад WA = 2.201; вклад в RMS^2 = 180.515
R7: активно; alpha = 0.000; z = 100.000
  (impact.High И urgency.High) = 0.000
    impact.High = 0.142
    urgency.High = 0.002
  alpha*z = 0.035; alpha*z^2 = 3.507
  Нормированный вес = 0.000; вклад WA = 0.037; вклад в RMS^2 = 3.697
Сумма alpha = 0.949
Сумма alpha*z = 35.227
Сумма alpha*z^2 = 1476.735
Priority (WA) = 37.134
Priority (RMS) = 39.455

Инцидент: INC-002
Impact = 25.000; Urgency = 4.000
Операции: product
Фаззификация:
  impact.Low = 0.500
  impact.Medium = 0.381
  impact.High = 0.002
  urgency.Low = 0.231
  urgency.Medium = 0.941
  urgency.High = 0.027
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.116; z = 0.000
  (impact.Low И urgency.Low) = 0.116
    impact.Low = 0.500
    urgency.Low = 0.231
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.109; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.471; z = 25.000
  (impact.Low И urgency.Medium) = 0.471
    impact.Low = 0.500
    urgency.Medium = 0.941
  alpha*z = 11.765; alpha*z^2 = 294.118
  Нормированный вес = 0.444; вклад WA = 11.102; вклад в RMS^2 = 277.554
R3: активно; alpha = 0.088; z = 30.000
  (impact.Medium И urgency.Low) = 0.088
    impact.Medium = 0.381
    urgency.Low = 0.231
  alpha*z = 2.647; alpha*z^2 = 79.409
  Нормированный вес = 0.083; вклад WA = 2.498; вклад в RMS^2 = 74.937
R4: активно; alpha = 0.359; z = 50.000
  (impact.Medium И urgency.Medium) = 0.359
    impact.Medium = 0.381
    urgency.Medium = 0.941
  alpha*z = 17.937; alpha*z^2 = 896.874
  Нормированный вес = 0.339; вклад WA = 16.927; вклад в RMS^2 = 846.365
R5: активно; alpha = 0.014; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.014
    (impact.Low И urgency.High) = 0.013
      impact.Low = 0.500
      urgency.High = 0.027
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.002
      urgency.Low = 0.231
  alpha*z = 0.790; alpha*z^2 = 45.042
  Нормированный вес = 0.013; вклад WA = 0.746; вклад в RMS^2 = 42.505
R6: активно; alpha = 0.012; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.012
    (impact.Medium И urgency.High) = 0.010
      impact.Medium = 0.381
      urgency.High = 0.027
    (impact.High И urgency.Medium) = 0.002
      impact.High = 0.002
      urgency.Medium = 0.941
  alpha*z = 1.020; alpha*z^2 = 83.657
  Нормированный вес = 0.012; вклад WA = 0.963; вклад в RMS^2 = 78.946
R7: активно; alpha = 0.000; z = 100.000
  (impact.High И urgency.High) = 0.000
    impact.High = 0.002
    urgency.High = 0.027
  alpha*z = 0.007; alpha*z^2 = 0.658
  Нормированный вес = 0.000; вклад WA = 0.006; вклад в RMS^2 = 0.621
Сумма alpha = 1.060
Сумма alpha*z = 34.166
Сумма alpha*z^2 = 1399.757
Priority (WA) = 32.242
Priority (RMS) = 36.345

Инцидент: INC-003
Impact = 60.000; Urgency = 6.000
Операции: product
Фаззификация:
  impact.Low = 0.015
  impact.Medium = 0.857
  impact.High = 0.142
  urgency.Low = 0.027
  urgency.Medium = 0.941
  urgency.High = 0.231
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.015
    urgency.Low = 0.027
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.014; z = 25.000
  (impact.Low И urgency.Medium) = 0.014
    impact.Low = 0.015
    urgency.Medium = 0.941
  alpha*z = 0.348; alpha*z^2 = 8.691
  Нормированный вес = 0.012; вклад WA = 0.292; вклад в RMS^2 = 7.309
R3: активно; alpha = 0.023; z = 30.000
  (impact.Medium И urgency.Low) = 0.023
    impact.Medium = 0.857
    urgency.Low = 0.027
  alpha*z = 0.684; alpha*z^2 = 20.514
  Нормированный вес = 0.019; вклад WA = 0.575; вклад в RMS^2 = 17.252
R4: активно; alpha = 0.807; z = 50.000
  (impact.Medium И urgency.Medium) = 0.807
    impact.Medium = 0.857
    urgency.Medium = 0.941
  alpha*z = 40.329; alpha*z^2 = 2016.463
  Нормированный вес = 0.678; вклад WA = 33.916; вклад в RMS^2 = 1695.807
R5: активно; alpha = 0.007; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.007
    (impact.Low И urgency.High) = 0.003
      impact.Low = 0.015
      urgency.High = 0.231
    (impact.High И urgency.Low) = 0.004
      impact.High = 0.142
      urgency.Low = 0.027
  alpha*z = 0.409; alpha*z^2 = 23.327
  Нормированный вес = 0.006; вклад WA = 0.344; вклад в RMS^2 = 19.618
R6: активно; alpha = 0.305; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.305
    (impact.Medium И urgency.High) = 0.198
      impact.Medium = 0.857
      urgency.High = 0.231
    (impact.High И urgency.Medium) = 0.134
      impact.High = 0.142
      urgency.Medium = 0.941
  alpha*z = 25.042; alpha*z^2 = 2053.484
  Нормированный вес = 0.257; вклад WA = 21.060; вклад в RMS^2 = 1726.941
R7: активно; alpha = 0.033; z = 100.000
  (impact.High И urgency.High) = 0.033
    impact.High = 0.142
    urgency.High = 0.231
  alpha*z = 3.284; alpha*z^2 = 328.350
  Нормированный вес = 0.028; вклад WA = 2.761; вклад в RMS^2 = 276.136
Сумма alpha = 1.189
Сумма alpha*z = 70.096
Сумма alpha*z^2 = 4450.829
Priority (WA) = 58.949
Priority (RMS) = 61.181

Инцидент: INC-004
Impact = 50.000; Urgency = 7.000
Операции: product
Фаззификация:
  impact.Low = 0.047
  impact.Medium = 1.000
  impact.High = 0.047
  urgency.Low = 0.008
  urgency.Medium = 0.500
  urgency.High = 0.500
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.047
    urgency.Low = 0.008
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.024; z = 25.000
  (impact.Low И urgency.Medium) = 0.024
    impact.Low = 0.047
    urgency.Medium = 0.500
  alpha*z = 0.593; alpha*z^2 = 14.821
  Нормированный вес = 0.022; вклад WA = 0.543; вклад в RMS^2 = 13.573
R3: активно; alpha = 0.008; z = 30.000
  (impact.Medium И urgency.Low) = 0.008
    impact.Medium = 1.000
    urgency.Low = 0.008
  alpha*z = 0.245; alpha*z^2 = 7.346
  Нормированный вес = 0.007; вклад WA = 0.224; вклад в RMS^2 = 6.728
R4: активно; alpha = 0.500; z = 50.000
  (impact.Medium И urgency.Medium) = 0.500
    impact.Medium = 1.000
    urgency.Medium = 0.500
  alpha*z = 25.000; alpha*z^2 = 1250.000
  Нормированный вес = 0.458; вклад WA = 22.895; вклад в RMS^2 = 1144.769
R5: активно; alpha = 0.024; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.024
    (impact.Low И urgency.High) = 0.024
      impact.Low = 0.047
      urgency.High = 0.500
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.047
      urgency.Low = 0.008
  alpha*z = 1.373; alpha*z^2 = 78.271
  Нормированный вес = 0.022; вклад WA = 1.258; вклад в RMS^2 = 71.682
R6: активно; alpha = 0.512; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.512
    (impact.Medium И urgency.High) = 0.500
      impact.Medium = 1.000
      urgency.High = 0.500
    (impact.High И urgency.Medium) = 0.024
      impact.High = 0.047
      urgency.Medium = 0.500
  alpha*z = 41.972; alpha*z^2 = 3441.723
  Нормированный вес = 0.469; вклад WA = 38.439; вклад в RMS^2 = 3151.983
R7: активно; alpha = 0.024; z = 100.000
  (impact.High И urgency.High) = 0.024
    impact.High = 0.047
    urgency.High = 0.500
  alpha*z = 2.371; alpha*z^2 = 237.129
  Нормированный вес = 0.022; вклад WA = 2.172; вклад в RMS^2 = 217.167
Сумма alpha = 1.092
Сумма alpha*z = 71.554
Сумма alpha*z^2 = 5029.290
Priority (WA) = 65.531
Priority (RMS) = 67.867

Инцидент: INC-005
Impact = 20.000; Urgency = 8.000
Операции: product
Фаззификация:
  impact.Low = 0.646
  impact.Medium = 0.249
  impact.High = 0.001
  urgency.Low = 0.002
  urgency.Medium = 0.165
  urgency.High = 0.769
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.002; z = 0.000
  (impact.Low И urgency.Low) = 0.002
    impact.Low = 0.646
    urgency.Low = 0.002
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.002; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.107; z = 25.000
  (impact.Low И urgency.Medium) = 0.107
    impact.Low = 0.646
    urgency.Medium = 0.165
  alpha*z = 2.663; alpha*z^2 = 66.563
  Нормированный вес = 0.127; вклад WA = 3.174; вклад в RMS^2 = 79.344
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.249
    urgency.Low = 0.002
  alpha*z = 0.018; alpha*z^2 = 0.555
  Нормированный вес = 0.001; вклад WA = 0.022; вклад в RMS^2 = 0.661
R4: активно; alpha = 0.041; z = 50.000
  (impact.Medium И urgency.Medium) = 0.041
    impact.Medium = 0.249
    urgency.Medium = 0.165
  alpha*z = 2.057; alpha*z^2 = 102.826
  Нормированный вес = 0.049; вклад WA = 2.451; вклад в RMS^2 = 122.571
R5: активно; alpha = 0.496; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.496
    (impact.Low И urgency.High) = 0.496
      impact.Low = 0.646
      urgency.High = 0.769
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.001
      urgency.Low = 0.002
  alpha*z = 28.284; alpha*z^2 = 1612.169
  Нормированный вес = 0.591; вклад WA = 33.715; вклад в RMS^2 = 1921.750
R6: активно; alpha = 0.192; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.192
    (impact.Medium И urgency.High) = 0.192
      impact.Medium = 0.249
      urgency.High = 0.769
    (impact.High И urgency.Medium) = 0.000
      impact.High = 0.001
      urgency.Medium = 0.165
  alpha*z = 15.729; alpha*z^2 = 1289.761
  Нормированный вес = 0.229; вклад WA = 18.749; вклад в RMS^2 = 1537.431
R7: активно; alpha = 0.001; z = 100.000
  (impact.High И urgency.High) = 0.001
    impact.High = 0.001
    urgency.High = 0.769
  alpha*z = 0.104; alpha*z^2 = 10.441
  Нормированный вес = 0.001; вклад WA = 0.124; вклад в RMS^2 = 12.445
Сумма alpha = 0.839
Сумма alpha*z = 48.854
Сумма alpha*z^2 = 3082.313
Priority (WA) = 58.236
Priority (RMS) = 60.615

Инцидент: INC-006
Impact = 10.000; Urgency = 3.000
Операции: product
Фаззификация:
  impact.Low = 0.858
  impact.Medium = 0.085
  impact.High = 0.000
  urgency.Low = 0.500
  urgency.Medium = 0.500
  urgency.High = 0.008
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.429; z = 0.000
  (impact.Low И urgency.Low) = 0.429
    impact.Low = 0.858
    urgency.Low = 0.500
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.451; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.429; z = 25.000
  (impact.Low И urgency.Medium) = 0.429
    impact.Low = 0.858
    urgency.Medium = 0.500
  alpha*z = 10.727; alpha*z^2 = 268.172
  Нормированный вес = 0.451; вклад WA = 11.281; вклад в RMS^2 = 282.015
R3: активно; alpha = 0.042; z = 30.000
  (impact.Medium И urgency.Low) = 0.042
    impact.Medium = 0.085
    urgency.Low = 0.500
  alpha*z = 1.270; alpha*z^2 = 38.096
  Нормированный вес = 0.045; вклад WA = 1.335; вклад в RMS^2 = 40.063
R4: активно; alpha = 0.042; z = 50.000
  (impact.Medium И urgency.Medium) = 0.042
    impact.Medium = 0.085
    urgency.Medium = 0.500
  alpha*z = 2.116; alpha*z^2 = 105.822
  Нормированный вес = 0.045; вклад WA = 2.226; вклад в RMS^2 = 111.285
R5: активно; alpha = 0.007; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.007
    (impact.Low И urgency.High) = 0.007
      impact.Low = 0.858
      urgency.High = 0.008
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.000
      urgency.Low = 0.500
  alpha*z = 0.411; alpha*z^2 = 23.419
  Нормированный вес = 0.008; вклад WA = 0.432; вклад в RMS^2 = 24.628
R6: активно; alpha = 0.001; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.001
    (impact.Medium И urgency.High) = 0.001
      impact.Medium = 0.085
      urgency.High = 0.008
    (impact.High И urgency.Medium) = 0.000
      impact.High = 0.000
      urgency.Medium = 0.500
  alpha*z = 0.073; alpha*z^2 = 6.022
  Нормированный вес = 0.001; вклад WA = 0.077; вклад в RMS^2 = 6.333
R7: активно; alpha = 0.000; z = 100.000
  (impact.High И urgency.High) = 0.000
    impact.High = 0.000
    urgency.High = 0.008
  alpha*z = 0.000; alpha*z^2 = 0.033
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.035
Сумма alpha = 0.951
Сумма alpha*z = 14.598
Сумма alpha*z^2 = 441.565
Priority (WA) = 15.351
Priority (RMS) = 21.549

Инцидент: INC-007
Impact = 40.000; Urgency = 9.000
Операции: product
Фаззификация:
  impact.Low = 0.142
  impact.Medium = 0.857
  impact.High = 0.015
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.917
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.142
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.008; z = 25.000
  (impact.Low И urgency.Medium) = 0.008
    impact.Low = 0.142
    urgency.Medium = 0.059
  alpha*z = 0.209; alpha*z^2 = 5.215
  Нормированный вес = 0.008; вклад WA = 0.211; вклад в RMS^2 = 5.273
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.857
    urgency.Low = 0.001
  alpha*z = 0.019; alpha*z^2 = 0.575
  Нормированный вес = 0.001; вклад WA = 0.019; вклад в RMS^2 = 0.582
R4: активно; alpha = 0.050; z = 50.000
  (impact.Medium И urgency.Medium) = 0.050
    impact.Medium = 0.857
    urgency.Medium = 0.059
  alpha*z = 2.521; alpha*z^2 = 126.029
  Нормированный вес = 0.051; вклад WA = 2.549; вклад в RMS^2 = 127.429
R5: активно; alpha = 0.130; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.130
    (impact.Low И urgency.High) = 0.130
      impact.Low = 0.142
      urgency.High = 0.917
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.015
      urgency.Low = 0.001
  alpha*z = 7.414; alpha*z^2 = 422.573
  Нормированный вес = 0.132; вклад WA = 7.496; вклад в RMS^2 = 427.267
R6: активно; alpha = 0.786; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.786
    (impact.Medium И urgency.High) = 0.786
      impact.Medium = 0.857
      urgency.High = 0.917
    (impact.High И urgency.Medium) = 0.001
      impact.High = 0.015
      urgency.Medium = 0.059
  alpha*z = 64.444; alpha*z^2 = 5284.421
  Нормированный вес = 0.795; вклад WA = 65.160; вклад в RMS^2 = 5343.126
R7: активно; alpha = 0.014; z = 100.000
  (impact.High И urgency.High) = 0.014
    impact.High = 0.015
    urgency.High = 0.917
  alpha*z = 1.355; alpha*z^2 = 135.452
  Нормированный вес = 0.014; вклад WA = 1.370; вклад в RMS^2 = 136.957
Сумма alpha = 0.989
Сумма alpha*z = 75.961
Сумма alpha*z^2 = 5974.266
Priority (WA) = 76.804
Priority (RMS) = 77.722

Инцидент: INC-008
Impact = 80.000; Urgency = 5.000
Операции: product
Фаззификация:
  impact.Low = 0.001
  impact.Medium = 0.249
  impact.High = 0.646
  urgency.Low = 0.083
  urgency.Medium = 1.000
  urgency.High = 0.083
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.001
    urgency.Low = 0.083
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.001; z = 25.000
  (impact.Low И urgency.Medium) = 0.001
    impact.Low = 0.001
    urgency.Medium = 1.000
  alpha*z = 0.034; alpha*z^2 = 0.849
  Нормированный вес = 0.001; вклад WA = 0.033; вклад в RMS^2 = 0.823
R3: активно; alpha = 0.021; z = 30.000
  (impact.Medium И urgency.Low) = 0.021
    impact.Medium = 0.249
    urgency.Low = 0.083
  alpha*z = 0.622; alpha*z^2 = 18.665
  Нормированный вес = 0.020; вклад WA = 0.603; вклад в RMS^2 = 18.085
R4: активно; alpha = 0.249; z = 50.000
  (impact.Medium И urgency.Medium) = 0.249
    impact.Medium = 0.249
    urgency.Medium = 1.000
  alpha*z = 12.468; alpha*z^2 = 623.381
  Нормированный вес = 0.242; вклад WA = 12.080; вклад в RMS^2 = 604.006
R5: активно; alpha = 0.054; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.054
    (impact.Low И urgency.High) = 0.000
      impact.Low = 0.001
      urgency.High = 0.083
    (impact.High И urgency.Low) = 0.054
      impact.High = 0.646
      urgency.Low = 0.083
  alpha*z = 3.067; alpha*z^2 = 174.822
  Нормированный вес = 0.052; вклад WA = 2.972; вклад в RMS^2 = 169.388
R6: активно; alpha = 0.653; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.653
    (impact.Medium И urgency.High) = 0.021
      impact.Medium = 0.249
      urgency.High = 0.083
    (impact.High И urgency.Medium) = 0.646
      impact.High = 0.646
      urgency.Medium = 1.000
  alpha*z = 53.546; alpha*z^2 = 4390.807
  Нормированный вес = 0.633; вклад WA = 51.882; вклад в RMS^2 = 4254.340
R7: активно; alpha = 0.054; z = 100.000
  (impact.High И urgency.High) = 0.054
    impact.High = 0.646
    urgency.High = 0.083
  alpha*z = 5.370; alpha*z^2 = 537.010
  Нормированный вес = 0.052; вклад WA = 5.203; вклад в RMS^2 = 520.319
Сумма alpha = 1.032
Сумма alpha*z = 75.107
Сумма alpha*z^2 = 5745.533
Priority (WA) = 72.773
Priority (RMS) = 74.612

Инцидент: INC-009
Impact = 35.000; Urgency = 9.000
Операции: product
Фаззификация:
  impact.Low = 0.231
  impact.Medium = 0.707
  impact.High = 0.008
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.917
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.231
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.014; z = 25.000
  (impact.Low И urgency.Medium) = 0.014
    impact.Low = 0.231
    urgency.Medium = 0.059
  alpha*z = 0.340; alpha*z^2 = 8.510
  Нормированный вес = 0.015; вклад WA = 0.369; вклад в RMS^2 = 9.214
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.707
    urgency.Low = 0.001
  alpha*z = 0.016; alpha*z^2 = 0.474
  Нормированный вес = 0.001; вклад WA = 0.017; вклад в RMS^2 = 0.514
R4: активно; alpha = 0.042; z = 50.000
  (impact.Medium И urgency.Medium) = 0.042
    impact.Medium = 0.707
    urgency.Medium = 0.059
  alpha*z = 2.078; alpha*z^2 = 103.919
  Нормированный вес = 0.045; вклад WA = 2.250; вклад в RMS^2 = 112.510
R5: активно; alpha = 0.212; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.212
    (impact.Low И urgency.High) = 0.212
      impact.Low = 0.231
      urgency.High = 0.917
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.008
      urgency.Low = 0.001
  alpha*z = 12.097; alpha*z^2 = 689.527
  Нормированный вес = 0.230; вклад WA = 13.097; вклад в RMS^2 = 746.534
R6: активно; alpha = 0.648; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.648
    (impact.Medium И urgency.High) = 0.648
      impact.Medium = 0.707
      urgency.High = 0.917
    (impact.High И urgency.Medium) = 0.000
      impact.High = 0.008
      urgency.Medium = 0.059
  alpha*z = 53.140; alpha*z^2 = 4357.445
  Нормированный вес = 0.702; вклад WA = 57.533; вклад в RMS^2 = 4717.695
R7: активно; alpha = 0.007; z = 100.000
  (impact.High И urgency.High) = 0.007
    impact.High = 0.008
    urgency.High = 0.917
  alpha*z = 0.748; alpha*z^2 = 74.837
  Нормированный вес = 0.008; вклад WA = 0.810; вклад в RMS^2 = 81.024
Сумма alpha = 0.924
Сумма alpha*z = 68.420
Сумма alpha*z^2 = 5234.712
Priority (WA) = 74.076
Priority (RMS) = 75.283

Инцидент: INC-010
Impact = 100.000; Urgency = 10.000
Операции: product
Фаззификация:
  impact.Low = 0.000
  impact.Medium = 0.021
  impact.High = 0.953
  urgency.Low = 0.000
  urgency.Medium = 0.025
  urgency.High = 0.973
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.000
    urgency.Low = 0.000
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.000; z = 25.000
  (impact.Low И urgency.Medium) = 0.000
    impact.Low = 0.000
    urgency.Medium = 0.025
  alpha*z = 0.000; alpha*z^2 = 0.002
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.002
R3: активно; alpha = 0.000; z = 30.000
  (impact.Medium И urgency.Low) = 0.000
    impact.Medium = 0.021
    urgency.Low = 0.000
  alpha*z = 0.000; alpha*z^2 = 0.004
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.004
R4: активно; alpha = 0.001; z = 50.000
  (impact.Medium И urgency.Medium) = 0.001
    impact.Medium = 0.021
    urgency.Medium = 0.025
  alpha*z = 0.026; alpha*z^2 = 1.317
  Нормированный вес = 0.001; вклад WA = 0.027; вклад в RMS^2 = 1.355
R5: активно; alpha = 0.000; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.000
    (impact.Low И urgency.High) = 0.000
      impact.Low = 0.000
      urgency.High = 0.973
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.953
      urgency.Low = 0.000
  alpha*z = 0.019; alpha*z^2 = 1.086
  Нормированный вес = 0.000; вклад WA = 0.020; вклад в RMS^2 = 1.117
R6: активно; alpha = 0.044; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.044
    (impact.Medium И urgency.High) = 0.021
      impact.Medium = 0.021
      urgency.High = 0.973
    (impact.High И urgency.Medium) = 0.024
      impact.High = 0.953
      urgency.Medium = 0.025
  alpha*z = 3.595; alpha*z^2 = 294.759
  Нормированный вес = 0.045; вклад WA = 3.698; вклад в RMS^2 = 303.267
R7: активно; alpha = 0.927; z = 100.000
  (impact.High И urgency.High) = 0.927
    impact.High = 0.953
    urgency.High = 0.973
  alpha*z = 92.724; alpha*z^2 = 9272.385
  Нормированный вес = 0.954; вклад WA = 95.400; вклад в RMS^2 = 9540.037
Сумма alpha = 0.972
Сумма alpha*z = 96.364
Сумма alpha*z^2 = 9569.553
Priority (WA) = 99.146
Priority (RMS) = 99.226

Рейтинг по WA (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 99.146 | 99.226 |
| 2 | INC-007 | 40.000 | 9.000 | 76.804 | 77.722 |
| 3 | INC-009 | 35.000 | 9.000 | 74.076 | 75.283 |
| 4 | INC-008 | 80.000 | 5.000 | 72.773 | 74.612 |
| 5 | INC-004 | 50.000 | 7.000 | 65.531 | 67.867 |
| 6 | INC-003 | 60.000 | 6.000 | 58.949 | 61.181 |
| 7 | INC-005 | 20.000 | 8.000 | 58.236 | 60.615 |
| 8 | INC-001 | 60.000 | 2.000 | 37.134 | 39.455 |
| 9 | INC-002 | 25.000 | 4.000 | 32.242 | 36.345 |
| 10 | INC-006 | 10.000 | 3.000 | 15.351 | 21.549 |

Рейтинг по RMS (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 99.146 | 99.226 |
| 2 | INC-007 | 40.000 | 9.000 | 76.804 | 77.722 |
| 3 | INC-009 | 35.000 | 9.000 | 74.076 | 75.283 |
| 4 | INC-008 | 80.000 | 5.000 | 72.773 | 74.612 |
| 5 | INC-004 | 50.000 | 7.000 | 65.531 | 67.867 |
| 6 | INC-003 | 60.000 | 6.000 | 58.949 | 61.181 |
| 7 | INC-005 | 20.000 | 8.000 | 58.236 | 60.615 |
| 8 | INC-001 | 60.000 | 2.000 | 37.134 | 39.455 |
| 9 | INC-002 | 25.000 | 4.000 | 32.242 | 36.345 |
| 10 | INC-006 | 10.000 | 3.000 | 15.351 | 21.549 |
```

### Эксперимент 2: другой тип Impact.Medium

```text
Инцидент: INC-001
Impact = 60.000; Urgency = 2.000
Операции: minmax
Фаззификация:
  impact.Low = 0.015
  impact.Medium = 0.953
  impact.High = 0.142
  urgency.Low = 0.769
  urgency.Medium = 0.165
  urgency.High = 0.002
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.015; z = 0.000
  (impact.Low И urgency.Low) = 0.015
    impact.Low = 0.015
    urgency.Low = 0.769
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.012; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.015; z = 25.000
  (impact.Low И urgency.Medium) = 0.015
    impact.Low = 0.015
    urgency.Medium = 0.165
  alpha*z = 0.369; alpha*z^2 = 9.234
  Нормированный вес = 0.012; вклад WA = 0.296; вклад в RMS^2 = 7.392
R3: активно; alpha = 0.769; z = 30.000
  (impact.Medium И urgency.Low) = 0.769
    impact.Medium = 0.953
    urgency.Low = 0.769
  alpha*z = 23.056; alpha*z^2 = 691.672
  Нормированный вес = 0.615; вклад WA = 18.456; вклад в RMS^2 = 553.694
R4: активно; alpha = 0.165; z = 50.000
  (impact.Medium И urgency.Medium) = 0.165
    impact.Medium = 0.953
    urgency.Medium = 0.165
  alpha*z = 8.247; alpha*z^2 = 412.371
  Нормированный вес = 0.132; вклад WA = 6.602; вклад в RMS^2 = 330.109
R5: активно; alpha = 0.142; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.142
    (impact.Low И urgency.High) = 0.002
      impact.Low = 0.015
      urgency.High = 0.002
    (impact.High И urgency.Low) = 0.142
      impact.High = 0.142
      urgency.Low = 0.769
  alpha*z = 8.086; alpha*z^2 = 460.874
  Нормированный вес = 0.114; вклад WA = 6.473; вклад в RMS^2 = 368.937
R6: активно; alpha = 0.142; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.142
    (impact.Medium И urgency.High) = 0.002
      impact.Medium = 0.953
      urgency.High = 0.002
    (impact.High И urgency.Medium) = 0.142
      impact.High = 0.142
      urgency.Medium = 0.165
  alpha*z = 11.632; alpha*z^2 = 953.807
  Нормированный вес = 0.114; вклад WA = 9.311; вклад в RMS^2 = 763.536
R7: активно; alpha = 0.002; z = 100.000
  (impact.High И urgency.High) = 0.002
    impact.High = 0.142
    urgency.High = 0.002
  alpha*z = 0.247; alpha*z^2 = 24.726
  Нормированный вес = 0.002; вклад WA = 0.198; вклад в RMS^2 = 19.794
Сумма alpha = 1.249
Сумма alpha*z = 51.637
Сумма alpha*z^2 = 2552.684
Priority (WA) = 41.336
Priority (RMS) = 45.205

Инцидент: INC-002
Impact = 25.000; Urgency = 4.000
Операции: minmax
Фаззификация:
  impact.Low = 0.500
  impact.Medium = 0.341
  impact.High = 0.002
  urgency.Low = 0.231
  urgency.Medium = 0.941
  urgency.High = 0.027
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.231; z = 0.000
  (impact.Low И urgency.Low) = 0.231
    impact.Low = 0.500
    urgency.Low = 0.231
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.170; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.500; z = 25.000
  (impact.Low И urgency.Medium) = 0.500
    impact.Low = 0.500
    urgency.Medium = 0.941
  alpha*z = 12.500; alpha*z^2 = 312.500
  Нормированный вес = 0.368; вклад WA = 9.197; вклад в RMS^2 = 229.917
R3: активно; alpha = 0.231; z = 30.000
  (impact.Medium И urgency.Low) = 0.231
    impact.Medium = 0.341
    urgency.Low = 0.231
  alpha*z = 6.944; alpha*z^2 = 208.328
  Нормированный вес = 0.170; вклад WA = 5.109; вклад в RMS^2 = 153.274
R4: активно; alpha = 0.341; z = 50.000
  (impact.Medium И urgency.Medium) = 0.341
    impact.Medium = 0.341
    urgency.Medium = 0.941
  alpha*z = 17.029; alpha*z^2 = 851.429
  Нормированный вес = 0.251; вклад WA = 12.528; вклад в RMS^2 = 626.425
R5: активно; alpha = 0.027; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.027
    (impact.Low И urgency.High) = 0.027
      impact.Low = 0.500
      urgency.High = 0.027
    (impact.High И urgency.Low) = 0.002
      impact.High = 0.002
      urgency.Low = 0.231
  alpha*z = 1.516; alpha*z^2 = 86.414
  Нормированный вес = 0.020; вклад WA = 1.115; вклад в RMS^2 = 63.577
R6: активно; alpha = 0.027; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.027
    (impact.Medium И urgency.High) = 0.027
      impact.Medium = 0.341
      urgency.High = 0.027
    (impact.High И urgency.Medium) = 0.002
      impact.High = 0.002
      urgency.Medium = 0.941
  alpha*z = 2.181; alpha*z^2 = 178.838
  Нормированный вес = 0.020; вклад WA = 1.605; вклад в RMS^2 = 131.577
R7: активно; alpha = 0.002; z = 100.000
  (impact.High И urgency.High) = 0.002
    impact.High = 0.002
    urgency.High = 0.027
  alpha*z = 0.247; alpha*z^2 = 24.726
  Нормированный вес = 0.002; вклад WA = 0.182; вклад в RMS^2 = 18.192
Сумма alpha = 1.359
Сумма alpha*z = 40.417
Сумма alpha*z^2 = 1662.235
Priority (WA) = 29.736
Priority (RMS) = 34.971

Инцидент: INC-003
Impact = 60.000; Urgency = 6.000
Операции: minmax
Фаззификация:
  impact.Low = 0.015
  impact.Medium = 0.953
  impact.High = 0.142
  urgency.Low = 0.027
  urgency.Medium = 0.941
  urgency.High = 0.231
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.015; z = 0.000
  (impact.Low И urgency.Low) = 0.015
    impact.Low = 0.015
    urgency.Low = 0.027
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.011; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.015; z = 25.000
  (impact.Low И urgency.Medium) = 0.015
    impact.Low = 0.015
    urgency.Medium = 0.941
  alpha*z = 0.369; alpha*z^2 = 9.234
  Нормированный вес = 0.011; вклад WA = 0.264; вклад в RMS^2 = 6.609
R3: активно; alpha = 0.027; z = 30.000
  (impact.Medium И urgency.Low) = 0.027
    impact.Medium = 0.953
    urgency.Low = 0.027
  alpha*z = 0.798; alpha*z^2 = 23.937
  Нормированный вес = 0.019; вклад WA = 0.571; вклад в RMS^2 = 17.132
R4: активно; alpha = 0.941; z = 50.000
  (impact.Medium И urgency.Medium) = 0.941
    impact.Medium = 0.953
    urgency.Medium = 0.941
  alpha*z = 47.059; alpha*z^2 = 2352.941
  Нормированный вес = 0.674; вклад WA = 33.680; вклад в RMS^2 = 1683.986
R5: активно; alpha = 0.027; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.027
    (impact.Low И urgency.High) = 0.015
      impact.Low = 0.015
      urgency.High = 0.231
    (impact.High И urgency.Low) = 0.027
      impact.High = 0.142
      urgency.Low = 0.027
  alpha*z = 1.516; alpha*z^2 = 86.414
  Нормированный вес = 0.019; вклад WA = 1.085; вклад в RMS^2 = 61.846
R6: активно; alpha = 0.231; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.231
    (impact.Medium И urgency.High) = 0.231
      impact.Medium = 0.953
      urgency.High = 0.231
    (impact.High И urgency.Medium) = 0.142
      impact.High = 0.142
      urgency.Medium = 0.941
  alpha*z = 18.981; alpha*z^2 = 1556.439
  Нормированный вес = 0.166; вклад WA = 13.585; вклад в RMS^2 = 1113.935
R7: активно; alpha = 0.142; z = 100.000
  (impact.High И urgency.High) = 0.142
    impact.High = 0.142
    urgency.High = 0.231
  alpha*z = 14.185; alpha*z^2 = 1418.511
  Нормированный вес = 0.102; вклад WA = 10.152; вклад в RMS^2 = 1015.220
Сумма alpha = 1.397
Сумма alpha*z = 82.908
Сумма alpha*z^2 = 5447.476
Priority (WA) = 59.337
Priority (RMS) = 62.440

Инцидент: INC-004
Impact = 50.000; Urgency = 7.000
Операции: minmax
Фаззификация:
  impact.Low = 0.047
  impact.Medium = 1.000
  impact.High = 0.047
  urgency.Low = 0.008
  urgency.Medium = 0.500
  urgency.High = 0.500
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.008; z = 0.000
  (impact.Low И urgency.Low) = 0.008
    impact.Low = 0.047
    urgency.Low = 0.008
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.007; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.047; z = 25.000
  (impact.Low И urgency.Medium) = 0.047
    impact.Low = 0.047
    urgency.Medium = 0.500
  alpha*z = 1.186; alpha*z^2 = 29.641
  Нормированный вес = 0.041; вклад WA = 1.023; вклад в RMS^2 = 25.584
R3: активно; alpha = 0.008; z = 30.000
  (impact.Medium И urgency.Low) = 0.008
    impact.Medium = 1.000
    urgency.Low = 0.008
  alpha*z = 0.245; alpha*z^2 = 7.346
  Нормированный вес = 0.007; вклад WA = 0.211; вклад в RMS^2 = 6.341
R4: активно; alpha = 0.500; z = 50.000
  (impact.Medium И urgency.Medium) = 0.500
    impact.Medium = 1.000
    urgency.Medium = 0.500
  alpha*z = 25.000; alpha*z^2 = 1250.000
  Нормированный вес = 0.432; вклад WA = 21.578; вклад в RMS^2 = 1078.886
R5: активно; alpha = 0.047; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.047
    (impact.Low И urgency.High) = 0.047
      impact.Low = 0.047
      urgency.High = 0.500
    (impact.High И urgency.Low) = 0.008
      impact.High = 0.047
      urgency.Low = 0.008
  alpha*z = 2.703; alpha*z^2 = 154.087
  Нормированный вес = 0.041; вклад WA = 2.333; вклад в RMS^2 = 132.994
R6: активно; alpha = 0.500; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.500
    (impact.Medium И urgency.High) = 0.500
      impact.Medium = 1.000
      urgency.High = 0.500
    (impact.High И urgency.Medium) = 0.047
      impact.High = 0.047
      urgency.Medium = 0.500
  alpha*z = 41.000; alpha*z^2 = 3362.000
  Нормированный вес = 0.432; вклад WA = 35.387; вклад в RMS^2 = 2901.771
R7: активно; alpha = 0.047; z = 100.000
  (impact.High И urgency.High) = 0.047
    impact.High = 0.047
    urgency.High = 0.500
  alpha*z = 4.743; alpha*z^2 = 474.259
  Нормированный вес = 0.041; вклад WA = 4.093; вклад в RMS^2 = 409.337
Сумма alpha = 1.159
Сумма alpha*z = 74.876
Сумма alpha*z^2 = 5277.333
Priority (WA) = 64.626
Priority (RMS) = 67.490

Инцидент: INC-005
Impact = 20.000; Urgency = 8.000
Операции: minmax
Фаззификация:
  impact.Low = 0.646
  impact.Medium = 0.199
  impact.High = 0.001
  urgency.Low = 0.002
  urgency.Medium = 0.165
  urgency.High = 0.769
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.002; z = 0.000
  (impact.Low И urgency.Low) = 0.002
    impact.Low = 0.646
    urgency.Low = 0.002
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.002; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.165; z = 25.000
  (impact.Low И urgency.Medium) = 0.165
    impact.Low = 0.646
    urgency.Medium = 0.165
  alpha*z = 4.124; alpha*z^2 = 103.093
  Нормированный вес = 0.140; вклад WA = 3.491; вклад в RMS^2 = 87.274
R3: активно; alpha = 0.002; z = 30.000
  (impact.Medium И urgency.Low) = 0.002
    impact.Medium = 0.199
    urgency.Low = 0.002
  alpha*z = 0.074; alpha*z^2 = 2.225
  Нормированный вес = 0.002; вклад WA = 0.063; вклад в RMS^2 = 1.884
R4: активно; alpha = 0.165; z = 50.000
  (impact.Medium И urgency.Medium) = 0.165
    impact.Medium = 0.199
    urgency.Medium = 0.165
  alpha*z = 8.247; alpha*z^2 = 412.371
  Нормированный вес = 0.140; вклад WA = 6.982; вклад в RMS^2 = 349.095
R5: активно; alpha = 0.646; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.646
    (impact.Low И urgency.High) = 0.646
      impact.Low = 0.646
      urgency.High = 0.769
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.001
      urgency.Low = 0.002
  alpha*z = 36.802; alpha*z^2 = 2097.737
  Нормированный вес = 0.547; вклад WA = 31.155; вклад в RMS^2 = 1775.848
R6: активно; alpha = 0.199; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.199
    (impact.Medium И urgency.High) = 0.199
      impact.Medium = 0.199
      urgency.High = 0.769
    (impact.High И urgency.Medium) = 0.001
      impact.High = 0.001
      urgency.Medium = 0.165
  alpha*z = 16.351; alpha*z^2 = 1340.781
  Нормированный вес = 0.169; вклад WA = 13.842; вклад в RMS^2 = 1135.044
R7: активно; alpha = 0.001; z = 100.000
  (impact.High И urgency.High) = 0.001
    impact.High = 0.001
    urgency.High = 0.769
  alpha*z = 0.136; alpha*z^2 = 13.585
  Нормированный вес = 0.001; вклад WA = 0.115; вклад в RMS^2 = 11.501
Сумма alpha = 1.181
Сумма alpha*z = 65.735
Сумма alpha*z^2 = 3969.793
Priority (WA) = 55.648
Priority (RMS) = 57.971

Инцидент: INC-006
Impact = 10.000; Urgency = 3.000
Операции: minmax
Фаззификация:
  impact.Low = 0.858
  impact.Medium = 0.073
  impact.High = 0.000
  urgency.Low = 0.500
  urgency.Medium = 0.500
  urgency.High = 0.008
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.500; z = 0.000
  (impact.Low И urgency.Low) = 0.500
    impact.Low = 0.858
    urgency.Low = 0.500
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.430; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.500; z = 25.000
  (impact.Low И urgency.Medium) = 0.500
    impact.Low = 0.858
    urgency.Medium = 0.500
  alpha*z = 12.500; alpha*z^2 = 312.500
  Нормированный вес = 0.430; вклад WA = 10.750; вклад в RMS^2 = 268.740
R3: активно; alpha = 0.073; z = 30.000
  (impact.Medium И urgency.Low) = 0.073
    impact.Medium = 0.073
    urgency.Low = 0.500
  alpha*z = 2.191; alpha*z^2 = 65.745
  Нормированный вес = 0.063; вклад WA = 1.885; вклад в RMS^2 = 56.538
R4: активно; alpha = 0.073; z = 50.000
  (impact.Medium И urgency.Medium) = 0.073
    impact.Medium = 0.073
    urgency.Medium = 0.500
  alpha*z = 3.652; alpha*z^2 = 182.624
  Нормированный вес = 0.063; вклад WA = 3.141; вклад в RMS^2 = 157.051
R5: активно; alpha = 0.008; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.008
    (impact.Low И urgency.High) = 0.008
      impact.Low = 0.858
      urgency.High = 0.008
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.000
      urgency.Low = 0.500
  alpha*z = 0.465; alpha*z^2 = 26.520
  Нормированный вес = 0.007; вклад WA = 0.400; вклад в RMS^2 = 22.807
R6: активно; alpha = 0.008; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.008
    (impact.Medium И urgency.High) = 0.008
      impact.Medium = 0.073
      urgency.High = 0.008
    (impact.High И urgency.Medium) = 0.000
      impact.High = 0.000
      urgency.Medium = 0.500
  alpha*z = 0.669; alpha*z^2 = 54.885
  Нормированный вес = 0.007; вклад WA = 0.576; вклад в RMS^2 = 47.199
R7: активно; alpha = 0.000; z = 100.000
  (impact.High И urgency.High) = 0.000
    impact.High = 0.000
    urgency.High = 0.008
  alpha*z = 0.041; alpha*z^2 = 4.096
  Нормированный вес = 0.000; вклад WA = 0.035; вклад в RMS^2 = 3.522
Сумма alpha = 1.163
Сумма alpha*z = 19.520
Сумма alpha*z^2 = 646.369
Priority (WA) = 16.786
Priority (RMS) = 23.577

Инцидент: INC-007
Impact = 40.000; Urgency = 9.000
Операции: minmax
Фаззификация:
  impact.Low = 0.142
  impact.Medium = 0.953
  impact.High = 0.015
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.917
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.142
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.059; z = 25.000
  (impact.Low И urgency.Medium) = 0.059
    impact.Low = 0.142
    urgency.Medium = 0.059
  alpha*z = 1.471; alpha*z^2 = 36.765
  Нормированный вес = 0.049; вклад WA = 1.233; вклад в RMS^2 = 30.828
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.953
    urgency.Low = 0.001
  alpha*z = 0.022; alpha*z^2 = 0.671
  Нормированный вес = 0.001; вклад WA = 0.019; вклад в RMS^2 = 0.563
R4: активно; alpha = 0.059; z = 50.000
  (impact.Medium И urgency.Medium) = 0.059
    impact.Medium = 0.953
    urgency.Medium = 0.059
  alpha*z = 2.941; alpha*z^2 = 147.059
  Нормированный вес = 0.049; вклад WA = 2.466; вклад в RMS^2 = 123.310
R5: активно; alpha = 0.142; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.142
    (impact.Low И urgency.High) = 0.142
      impact.Low = 0.142
      urgency.High = 0.917
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.015
      urgency.Low = 0.001
  alpha*z = 8.086; alpha*z^2 = 460.874
  Нормированный вес = 0.119; вклад WA = 6.780; вклад в RMS^2 = 386.448
R6: активно; alpha = 0.917; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.917
    (impact.Medium И urgency.High) = 0.917
      impact.Medium = 0.953
      urgency.High = 0.917
    (impact.High И urgency.Medium) = 0.015
      impact.High = 0.015
      urgency.Medium = 0.059
  alpha*z = 75.180; alpha*z^2 = 6164.747
  Нормированный вес = 0.769; вклад WA = 63.039; вклад в RMS^2 = 5169.202
R7: активно; alpha = 0.015; z = 100.000
  (impact.High И urgency.High) = 0.015
    impact.High = 0.015
    urgency.High = 0.917
  alpha*z = 1.477; alpha*z^2 = 147.740
  Нормированный вес = 0.012; вклад WA = 1.239; вклад в RMS^2 = 123.882
Сумма alpha = 1.193
Сумма alpha*z = 89.177
Сумма alpha*z^2 = 6957.856
Priority (WA) = 74.776
Priority (RMS) = 76.382

Инцидент: INC-008
Impact = 80.000; Urgency = 5.000
Операции: minmax
Фаззификация:
  impact.Low = 0.001
  impact.Medium = 0.199
  impact.High = 0.646
  urgency.Low = 0.083
  urgency.Medium = 1.000
  urgency.High = 0.083
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.001
    urgency.Low = 0.083
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.001; z = 25.000
  (impact.Low И urgency.Medium) = 0.001
    impact.Low = 0.001
    urgency.Medium = 1.000
  alpha*z = 0.034; alpha*z^2 = 0.849
  Нормированный вес = 0.001; вклад WA = 0.031; вклад в RMS^2 = 0.774
R3: активно; alpha = 0.083; z = 30.000
  (impact.Medium И urgency.Low) = 0.083
    impact.Medium = 0.199
    urgency.Low = 0.083
  alpha*z = 2.495; alpha*z^2 = 74.855
  Нормированный вес = 0.076; вклад WA = 2.274; вклад в RMS^2 = 68.218
R4: активно; alpha = 0.199; z = 50.000
  (impact.Medium И urgency.Medium) = 0.199
    impact.Medium = 0.199
    urgency.Medium = 1.000
  alpha*z = 9.970; alpha*z^2 = 498.506
  Нормированный вес = 0.182; вклад WA = 9.086; вклад в RMS^2 = 454.305
R5: активно; alpha = 0.083; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.083
    (impact.Low И urgency.High) = 0.001
      impact.Low = 0.001
      urgency.High = 0.083
    (impact.High И urgency.Low) = 0.083
      impact.High = 0.646
      urgency.Low = 0.083
  alpha*z = 4.741; alpha*z^2 = 270.228
  Нормированный вес = 0.076; вклад WA = 4.320; вклад в RMS^2 = 246.268
R6: активно; alpha = 0.646; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.646
    (impact.Medium И urgency.High) = 0.083
      impact.Medium = 0.199
      urgency.High = 0.083
    (impact.High И urgency.Medium) = 0.646
      impact.High = 0.646
      urgency.Medium = 1.000
  alpha*z = 52.944; alpha*z^2 = 4341.393
  Нормированный вес = 0.588; вклад WA = 48.249; вклад в RMS^2 = 3956.455
R7: активно; alpha = 0.083; z = 100.000
  (impact.High И urgency.High) = 0.083
    impact.High = 0.646
    urgency.High = 0.083
  alpha*z = 8.317; alpha*z^2 = 831.727
  Нормированный вес = 0.076; вклад WA = 7.580; вклад в RMS^2 = 757.980
Сумма alpha = 1.097
Сумма alpha*z = 78.501
Сумма alpha*z^2 = 6017.558
Priority (WA) = 71.541
Priority (RMS) = 74.054

Инцидент: INC-009
Impact = 35.000; Urgency = 9.000
Операции: minmax
Фаззификация:
  impact.Low = 0.231
  impact.Medium = 0.799
  impact.High = 0.008
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.917
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.231
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.059; z = 25.000
  (impact.Low И urgency.Medium) = 0.059
    impact.Low = 0.231
    urgency.Medium = 0.059
  alpha*z = 1.471; alpha*z^2 = 36.765
  Нормированный вес = 0.051; вклад WA = 1.270; вклад в RMS^2 = 31.744
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.799
    urgency.Low = 0.001
  alpha*z = 0.022; alpha*z^2 = 0.671
  Нормированный вес = 0.001; вклад WA = 0.019; вклад в RMS^2 = 0.580
R4: активно; alpha = 0.059; z = 50.000
  (impact.Medium И urgency.Medium) = 0.059
    impact.Medium = 0.799
    urgency.Medium = 0.059
  alpha*z = 2.941; alpha*z^2 = 147.059
  Нормированный вес = 0.051; вклад WA = 2.539; вклад в RMS^2 = 126.974
R5: активно; alpha = 0.231; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.231
    (impact.Low И urgency.High) = 0.231
      impact.Low = 0.231
      urgency.High = 0.917
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.008
      urgency.Low = 0.001
  alpha*z = 13.194; alpha*z^2 = 752.063
  Нормированный вес = 0.200; вклад WA = 11.392; вклад в RMS^2 = 649.350
R6: активно; alpha = 0.799; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.799
    (impact.Medium И urgency.High) = 0.799
      impact.Medium = 0.799
      urgency.High = 0.917
    (impact.High И urgency.Medium) = 0.008
      impact.High = 0.008
      urgency.Medium = 0.059
  alpha*z = 65.551; alpha*z^2 = 5375.172
  Нормированный вес = 0.690; вклад WA = 56.598; вклад в RMS^2 = 4641.059
R7: активно; alpha = 0.008; z = 100.000
  (impact.High И urgency.High) = 0.008
    impact.High = 0.008
    urgency.High = 0.917
  alpha*z = 0.816; alpha*z^2 = 81.626
  Нормированный вес = 0.007; вклад WA = 0.705; вклад в RMS^2 = 70.478
Сумма alpha = 1.158
Сумма alpha*z = 83.995
Сумма alpha*z^2 = 6393.356
Priority (WA) = 72.524
Priority (RMS) = 74.298

Инцидент: INC-010
Impact = 100.000; Urgency = 10.000
Операции: minmax
Фаззификация:
  impact.Low = 0.000
  impact.Medium = 0.031
  impact.High = 0.953
  urgency.Low = 0.000
  urgency.Medium = 0.025
  urgency.High = 0.973
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.000
    urgency.Low = 0.000
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.000; z = 25.000
  (impact.Low И urgency.Medium) = 0.000
    impact.Low = 0.000
    urgency.Medium = 0.025
  alpha*z = 0.003; alpha*z^2 = 0.077
  Нормированный вес = 0.000; вклад WA = 0.003; вклад в RMS^2 = 0.076
R3: активно; alpha = 0.000; z = 30.000
  (impact.Medium И urgency.Low) = 0.000
    impact.Medium = 0.031
    urgency.Low = 0.000
  alpha*z = 0.007; alpha*z^2 = 0.202
  Нормированный вес = 0.000; вклад WA = 0.007; вклад в RMS^2 = 0.200
R4: активно; alpha = 0.025; z = 50.000
  (impact.Medium И urgency.Medium) = 0.025
    impact.Medium = 0.031
    urgency.Medium = 0.025
  alpha*z = 1.248; alpha*z^2 = 62.402
  Нормированный вес = 0.025; вклад WA = 1.236; вклад в RMS^2 = 61.815
R5: активно; alpha = 0.000; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.000
    (impact.Low И urgency.High) = 0.000
      impact.Low = 0.000
      urgency.High = 0.973
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.953
      urgency.Low = 0.000
  alpha*z = 0.013; alpha*z^2 = 0.730
  Нормированный вес = 0.000; вклад WA = 0.013; вклад в RMS^2 = 0.724
R6: активно; alpha = 0.031; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.031
    (impact.Medium И urgency.High) = 0.031
      impact.Medium = 0.031
      urgency.High = 0.973
    (impact.High И urgency.Medium) = 0.025
      impact.High = 0.953
      urgency.Medium = 0.025
  alpha*z = 2.564; alpha*z^2 = 210.258
  Нормированный вес = 0.031; вклад WA = 2.540; вклад в RMS^2 = 208.279
R7: активно; alpha = 0.953; z = 100.000
  (impact.High И urgency.High) = 0.953
    impact.High = 0.953
    urgency.High = 0.973
  alpha*z = 95.257; alpha*z^2 = 9525.741
  Нормированный вес = 0.944; вклад WA = 94.361; вклад в RMS^2 = 9436.087
Сумма alpha = 1.010
Сумма alpha*z = 99.092
Сумма alpha*z^2 = 9799.411
Priority (WA) = 98.160
Priority (RMS) = 98.525

Рейтинг по WA (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 98.160 | 98.525 |
| 2 | INC-007 | 40.000 | 9.000 | 74.776 | 76.382 |
| 3 | INC-009 | 35.000 | 9.000 | 72.524 | 74.298 |
| 4 | INC-008 | 80.000 | 5.000 | 71.541 | 74.054 |
| 5 | INC-004 | 50.000 | 7.000 | 64.626 | 67.490 |
| 6 | INC-003 | 60.000 | 6.000 | 59.337 | 62.440 |
| 7 | INC-005 | 20.000 | 8.000 | 55.648 | 57.971 |
| 8 | INC-001 | 60.000 | 2.000 | 41.336 | 45.205 |
| 9 | INC-002 | 25.000 | 4.000 | 29.736 | 34.971 |
| 10 | INC-006 | 10.000 | 3.000 | 16.786 | 23.577 |

Рейтинг по RMS (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 98.160 | 98.525 |
| 2 | INC-007 | 40.000 | 9.000 | 74.776 | 76.382 |
| 3 | INC-009 | 35.000 | 9.000 | 72.524 | 74.298 |
| 4 | INC-008 | 80.000 | 5.000 | 71.541 | 74.054 |
| 5 | INC-004 | 50.000 | 7.000 | 64.626 | 67.490 |
| 6 | INC-003 | 60.000 | 6.000 | 59.337 | 62.440 |
| 7 | INC-005 | 20.000 | 8.000 | 55.648 | 57.971 |
| 8 | INC-001 | 60.000 | 2.000 | 41.336 | 45.205 |
| 9 | INC-002 | 25.000 | 4.000 | 29.736 | 34.971 |
| 10 | INC-006 | 10.000 | 3.000 | 16.786 | 23.577 |
```

### Эксперимент 3: изменение трёх функций

```text
Инцидент: INC-001
Impact = 60.000; Urgency = 2.000
Операции: minmax
Фаззификация:
  impact.Low = 0.019
  impact.Medium = 0.880
  impact.High = 0.142
  urgency.Low = 0.769
  urgency.Medium = 0.165
  urgency.High = 0.004
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.019; z = 0.000
  (impact.Low И urgency.Low) = 0.019
    impact.Low = 0.019
    urgency.Low = 0.769
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.015; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.019; z = 25.000
  (impact.Low И urgency.Medium) = 0.019
    impact.Low = 0.019
    urgency.Medium = 0.165
  alpha*z = 0.468; alpha*z^2 = 11.692
  Нормированный вес = 0.015; вклад WA = 0.372; вклад в RMS^2 = 9.293
R3: активно; alpha = 0.769; z = 30.000
  (impact.Medium И urgency.Low) = 0.769
    impact.Medium = 0.880
    urgency.Low = 0.769
  alpha*z = 23.056; alpha*z^2 = 691.672
  Нормированный вес = 0.611; вклад WA = 18.325; вклад в RMS^2 = 549.763
R4: активно; alpha = 0.165; z = 50.000
  (impact.Medium И urgency.Medium) = 0.165
    impact.Medium = 0.880
    urgency.Medium = 0.165
  alpha*z = 8.247; alpha*z^2 = 412.371
  Нормированный вес = 0.131; вклад WA = 6.555; вклад в RMS^2 = 327.765
R5: активно; alpha = 0.142; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.142
    (impact.Low И urgency.High) = 0.004
      impact.Low = 0.019
      urgency.High = 0.004
    (impact.High И urgency.Low) = 0.142
      impact.High = 0.142
      urgency.Low = 0.769
  alpha*z = 8.086; alpha*z^2 = 460.874
  Нормированный вес = 0.113; вклад WA = 6.427; вклад в RMS^2 = 366.317
R6: активно; alpha = 0.142; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.142
    (impact.Medium И urgency.High) = 0.004
      impact.Medium = 0.880
      urgency.High = 0.004
    (impact.High И urgency.Medium) = 0.142
      impact.High = 0.142
      urgency.Medium = 0.165
  alpha*z = 11.632; alpha*z^2 = 953.807
  Нормированный вес = 0.113; вклад WA = 9.245; вклад в RMS^2 = 758.115
R7: активно; alpha = 0.004; z = 100.000
  (impact.High И urgency.High) = 0.004
    impact.High = 0.142
    urgency.High = 0.004
  alpha*z = 0.354; alpha*z^2 = 35.403
  Нормированный вес = 0.003; вклад WA = 0.281; вклад в RMS^2 = 28.139
Сумма alpha = 1.258
Сумма alpha*z = 51.842
Сумма alpha*z^2 = 2565.819
Priority (WA) = 41.206
Priority (RMS) = 45.160

Инцидент: INC-002
Impact = 25.000; Urgency = 4.000
Операции: minmax
Фаззификация:
  impact.Low = 0.560
  impact.Medium = 0.451
  impact.High = 0.002
  urgency.Low = 0.231
  urgency.Medium = 0.941
  urgency.High = 0.038
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.231; z = 0.000
  (impact.Low И urgency.Low) = 0.231
    impact.Low = 0.560
    urgency.Low = 0.231
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.149; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.560; z = 25.000
  (impact.Low И urgency.Medium) = 0.560
    impact.Low = 0.560
    urgency.Medium = 0.941
  alpha*z = 13.993; alpha*z^2 = 349.821
  Нормированный вес = 0.361; вклад WA = 9.021; вклад в RMS^2 = 225.525
R3: активно; alpha = 0.231; z = 30.000
  (impact.Medium И urgency.Low) = 0.231
    impact.Medium = 0.451
    urgency.Low = 0.231
  alpha*z = 6.944; alpha*z^2 = 208.328
  Нормированный вес = 0.149; вклад WA = 4.477; вклад в RMS^2 = 134.306
R4: активно; alpha = 0.451; z = 50.000
  (impact.Medium И urgency.Medium) = 0.451
    impact.Medium = 0.451
    urgency.Medium = 0.941
  alpha*z = 22.531; alpha*z^2 = 1126.571
  Нормированный вес = 0.291; вклад WA = 14.526; вклад в RMS^2 = 726.285
R5: активно; alpha = 0.038; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.038
    (impact.Low И urgency.High) = 0.038
      impact.Low = 0.560
      urgency.High = 0.038
    (impact.High И urgency.Low) = 0.002
      impact.High = 0.002
      urgency.Low = 0.231
  alpha*z = 2.148; alpha*z^2 = 122.448
  Нормированный вес = 0.024; вклад WA = 1.385; вклад в RMS^2 = 78.941
R6: активно; alpha = 0.038; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.038
    (impact.Medium И urgency.High) = 0.038
      impact.Medium = 0.451
      urgency.High = 0.038
    (impact.High И urgency.Medium) = 0.002
      impact.High = 0.002
      urgency.Medium = 0.941
  alpha*z = 3.090; alpha*z^2 = 253.413
  Нормированный вес = 0.024; вклад WA = 1.992; вклад в RMS^2 = 163.372
R7: активно; alpha = 0.002; z = 100.000
  (impact.High И urgency.High) = 0.002
    impact.High = 0.002
    urgency.High = 0.038
  alpha*z = 0.247; alpha*z^2 = 24.726
  Нормированный вес = 0.002; вклад WA = 0.159; вклад в RMS^2 = 15.941
Сумма alpha = 1.551
Сумма alpha*z = 48.954
Сумма alpha*z^2 = 2085.307
Priority (WA) = 31.560
Priority (RMS) = 36.666

Инцидент: INC-003
Impact = 60.000; Urgency = 6.000
Операции: minmax
Фаззификация:
  impact.Low = 0.019
  impact.Medium = 0.880
  impact.High = 0.142
  urgency.Low = 0.027
  urgency.Medium = 0.941
  urgency.High = 0.302
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.019; z = 0.000
  (impact.Low И urgency.Low) = 0.019
    impact.Low = 0.019
    urgency.Low = 0.027
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.013; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.019; z = 25.000
  (impact.Low И urgency.Medium) = 0.019
    impact.Low = 0.019
    urgency.Medium = 0.941
  alpha*z = 0.468; alpha*z^2 = 11.692
  Нормированный вес = 0.013; вклад WA = 0.331; вклад в RMS^2 = 8.267
R3: активно; alpha = 0.027; z = 30.000
  (impact.Medium И urgency.Low) = 0.027
    impact.Medium = 0.880
    urgency.Low = 0.027
  alpha*z = 0.798; alpha*z^2 = 23.937
  Нормированный вес = 0.019; вклад WA = 0.564; вклад в RMS^2 = 16.926
R4: активно; alpha = 0.880; z = 50.000
  (impact.Medium И urgency.Medium) = 0.880
    impact.Medium = 0.880
    urgency.Medium = 0.941
  alpha*z = 44.013; alpha*z^2 = 2200.650
  Нормированный вес = 0.622; вклад WA = 31.121; вклад в RMS^2 = 1556.051
R5: активно; alpha = 0.027; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.027
    (impact.Low И urgency.High) = 0.019
      impact.Low = 0.019
      urgency.High = 0.302
    (impact.High И urgency.Low) = 0.027
      impact.High = 0.142
      urgency.Low = 0.027
  alpha*z = 1.516; alpha*z^2 = 86.414
  Нормированный вес = 0.019; вклад WA = 1.072; вклад в RMS^2 = 61.102
R6: активно; alpha = 0.302; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.302
    (impact.Medium И urgency.High) = 0.302
      impact.Medium = 0.880
      urgency.High = 0.302
    (impact.High И urgency.Medium) = 0.142
      impact.High = 0.142
      urgency.Medium = 0.941
  alpha*z = 24.726; alpha*z^2 = 2027.520
  Нормированный вес = 0.213; вклад WA = 17.483; вклад в RMS^2 = 1433.633
R7: активно; alpha = 0.142; z = 100.000
  (impact.High И urgency.High) = 0.142
    impact.High = 0.142
    urgency.High = 0.302
  alpha*z = 14.185; alpha*z^2 = 1418.511
  Нормированный вес = 0.100; вклад WA = 10.030; вклад в RMS^2 = 1003.011
Сумма alpha = 1.414
Сумма alpha*z = 85.706
Сумма alpha*z^2 = 5768.723
Priority (WA) = 60.601
Priority (RMS) = 63.867

Инцидент: INC-004
Impact = 50.000; Urgency = 7.000
Операции: minmax
Фаззификация:
  impact.Low = 0.060
  impact.Medium = 1.000
  impact.High = 0.047
  urgency.Low = 0.008
  urgency.Medium = 0.500
  urgency.High = 0.589
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.008; z = 0.000
  (impact.Low И urgency.Low) = 0.008
    impact.Low = 0.060
    urgency.Low = 0.008
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.006; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.060; z = 25.000
  (impact.Low И urgency.Medium) = 0.060
    impact.Low = 0.060
    urgency.Medium = 0.500
  alpha*z = 1.488; alpha*z^2 = 37.203
  Нормированный вес = 0.047; вклад WA = 1.170; вклад в RMS^2 = 29.251
R3: активно; alpha = 0.008; z = 30.000
  (impact.Medium И urgency.Low) = 0.008
    impact.Medium = 1.000
    urgency.Low = 0.008
  alpha*z = 0.245; alpha*z^2 = 7.346
  Нормированный вес = 0.006; вклад WA = 0.193; вклад в RMS^2 = 5.776
R4: активно; alpha = 0.500; z = 50.000
  (impact.Medium И urgency.Medium) = 0.500
    impact.Medium = 1.000
    urgency.Medium = 0.500
  alpha*z = 25.000; alpha*z^2 = 1250.000
  Нормированный вес = 0.393; вклад WA = 19.657; вклад в RMS^2 = 982.828
R5: активно; alpha = 0.060; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.060
    (impact.Low И urgency.High) = 0.060
      impact.Low = 0.060
      urgency.High = 0.589
    (impact.High И urgency.Low) = 0.008
      impact.High = 0.047
      urgency.Low = 0.008
  alpha*z = 3.393; alpha*z^2 = 193.395
  Нормированный вес = 0.047; вклад WA = 2.668; вклад в RMS^2 = 152.059
R6: активно; alpha = 0.589; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.589
    (impact.Medium И urgency.High) = 0.589
      impact.Medium = 1.000
      urgency.High = 0.589
    (impact.High И urgency.Medium) = 0.047
      impact.High = 0.047
      urgency.Medium = 0.500
  alpha*z = 48.301; alpha*z^2 = 3960.708
  Нормированный вес = 0.463; вклад WA = 37.978; вклад в RMS^2 = 3114.155
R7: активно; alpha = 0.047; z = 100.000
  (impact.High И urgency.High) = 0.047
    impact.High = 0.047
    urgency.High = 0.589
  alpha*z = 4.743; alpha*z^2 = 474.259
  Нормированный вес = 0.037; вклад WA = 3.729; вклад в RMS^2 = 372.892
Сумма alpha = 1.272
Сумма alpha*z = 83.170
Сумма alpha*z^2 = 5922.910
Priority (WA) = 65.393
Priority (RMS) = 68.242

Инцидент: INC-005
Impact = 20.000; Urgency = 8.000
Операции: minmax
Фаззификация:
  impact.Low = 0.698
  impact.Medium = 0.317
  impact.High = 0.001
  urgency.Low = 0.002
  urgency.Medium = 0.165
  urgency.High = 0.826
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.002; z = 0.000
  (impact.Low И urgency.Low) = 0.002
    impact.Low = 0.698
    urgency.Low = 0.002
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.002; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.165; z = 25.000
  (impact.Low И urgency.Medium) = 0.165
    impact.Low = 0.698
    urgency.Medium = 0.165
  alpha*z = 4.124; alpha*z^2 = 103.093
  Нормированный вес = 0.122; вклад WA = 3.050; вклад в RMS^2 = 76.253
R3: активно; alpha = 0.002; z = 30.000
  (impact.Medium И urgency.Low) = 0.002
    impact.Medium = 0.317
    urgency.Low = 0.002
  alpha*z = 0.074; alpha*z^2 = 2.225
  Нормированный вес = 0.002; вклад WA = 0.055; вклад в RMS^2 = 1.646
R4: активно; alpha = 0.165; z = 50.000
  (impact.Medium И urgency.Medium) = 0.165
    impact.Medium = 0.317
    urgency.Medium = 0.165
  alpha*z = 8.247; alpha*z^2 = 412.371
  Нормированный вес = 0.122; вклад WA = 6.100; вклад в RMS^2 = 305.011
R5: активно; alpha = 0.698; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.698
    (impact.Low И urgency.High) = 0.698
      impact.Low = 0.698
      urgency.High = 0.826
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.001
      urgency.Low = 0.002
  alpha*z = 39.813; alpha*z^2 = 2269.313
  Нормированный вес = 0.517; вклад WA = 29.447; вклад в RMS^2 = 1678.503
R6: активно; alpha = 0.317; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.317
    (impact.Medium И urgency.High) = 0.317
      impact.Medium = 0.317
      urgency.High = 0.826
    (impact.High И urgency.Medium) = 0.001
      impact.High = 0.001
      urgency.Medium = 0.165
  alpha*z = 26.020; alpha*z^2 = 2133.665
  Нормированный вес = 0.235; вклад WA = 19.246; вклад в RMS^2 = 1578.170
R7: активно; alpha = 0.001; z = 100.000
  (impact.High И urgency.High) = 0.001
    impact.High = 0.001
    urgency.High = 0.826
  alpha*z = 0.136; alpha*z^2 = 13.585
  Нормированный вес = 0.001; вклад WA = 0.100; вклад в RMS^2 = 10.048
Сумма alpha = 1.352
Сумма alpha*z = 78.414
Сумма alpha*z^2 = 4934.253
Priority (WA) = 57.999
Priority (RMS) = 60.412

Инцидент: INC-006
Impact = 10.000; Urgency = 3.000
Операции: minmax
Фаззификация:
  impact.Low = 0.885
  impact.Medium = 0.130
  impact.High = 0.000
  urgency.Low = 0.500
  urgency.Medium = 0.500
  urgency.High = 0.012
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.500; z = 0.000
  (impact.Low И urgency.Low) = 0.500
    impact.Low = 0.885
    urgency.Low = 0.500
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.390; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.500; z = 25.000
  (impact.Low И urgency.Medium) = 0.500
    impact.Low = 0.885
    urgency.Medium = 0.500
  alpha*z = 12.500; alpha*z^2 = 312.500
  Нормированный вес = 0.390; вклад WA = 9.738; вклад в RMS^2 = 243.451
R3: активно; alpha = 0.130; z = 30.000
  (impact.Medium И urgency.Low) = 0.130
    impact.Medium = 0.130
    urgency.Low = 0.500
  alpha*z = 3.898; alpha*z^2 = 116.955
  Нормированный вес = 0.101; вклад WA = 3.037; вклад в RMS^2 = 91.113
R4: активно; alpha = 0.130; z = 50.000
  (impact.Medium И urgency.Medium) = 0.130
    impact.Medium = 0.130
    urgency.Medium = 0.500
  alpha*z = 6.497; alpha*z^2 = 324.874
  Нормированный вес = 0.101; вклад WA = 5.062; вклад в RMS^2 = 253.091
R5: активно; alpha = 0.012; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.012
    (impact.Low И urgency.High) = 0.012
      impact.Low = 0.885
      urgency.High = 0.012
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.000
      urgency.Low = 0.500
  alpha*z = 0.665; alpha*z^2 = 37.878
  Нормированный вес = 0.009; вклад WA = 0.518; вклад в RMS^2 = 29.509
R6: активно; alpha = 0.012; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.012
    (impact.Medium И urgency.High) = 0.012
      impact.Medium = 0.130
      urgency.High = 0.012
    (impact.High И urgency.Medium) = 0.000
      impact.High = 0.000
      urgency.Medium = 0.500
  alpha*z = 0.956; alpha*z^2 = 78.391
  Нормированный вес = 0.009; вклад WA = 0.745; вклад в RMS^2 = 61.070
R7: активно; alpha = 0.000; z = 100.000
  (impact.High И urgency.High) = 0.000
    impact.High = 0.000
    urgency.High = 0.012
  alpha*z = 0.041; alpha*z^2 = 4.096
  Нормированный вес = 0.000; вклад WA = 0.032; вклад в RMS^2 = 3.191
Сумма alpha = 1.284
Сумма alpha*z = 24.557
Сумма alpha*z^2 = 874.694
Priority (WA) = 19.131
Priority (RMS) = 26.104

Инцидент: INC-007
Impact = 40.000; Urgency = 9.000
Операции: minmax
Фаззификация:
  impact.Low = 0.174
  impact.Medium = 0.880
  impact.High = 0.015
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.940
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.174
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.059; z = 25.000
  (impact.Low И urgency.Medium) = 0.059
    impact.Low = 0.174
    urgency.Medium = 0.059
  alpha*z = 1.471; alpha*z^2 = 36.765
  Нормированный вес = 0.050; вклад WA = 1.238; вклад в RMS^2 = 30.951
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.880
    urgency.Low = 0.001
  alpha*z = 0.022; alpha*z^2 = 0.671
  Нормированный вес = 0.001; вклад WA = 0.019; вклад в RMS^2 = 0.565
R4: активно; alpha = 0.059; z = 50.000
  (impact.Medium И urgency.Medium) = 0.059
    impact.Medium = 0.880
    urgency.Medium = 0.059
  alpha*z = 2.941; alpha*z^2 = 147.059
  Нормированный вес = 0.050; вклад WA = 2.476; вклад в RMS^2 = 123.806
R5: активно; alpha = 0.174; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.174
    (impact.Low И urgency.High) = 0.174
      impact.Low = 0.174
      urgency.High = 0.940
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.015
      urgency.Low = 0.001
  alpha*z = 9.898; alpha*z^2 = 564.178
  Нормированный вес = 0.146; вклад WA = 8.333; вклад в RMS^2 = 474.969
R6: активно; alpha = 0.880; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.880
    (impact.Medium И urgency.High) = 0.880
      impact.Medium = 0.880
      urgency.High = 0.940
    (impact.High И urgency.Medium) = 0.015
      impact.High = 0.015
      urgency.Medium = 0.059
  alpha*z = 72.181; alpha*z^2 = 5918.868
  Нормированный вес = 0.741; вклад WA = 60.768; вклад в RMS^2 = 4982.968
R7: активно; alpha = 0.015; z = 100.000
  (impact.High И urgency.High) = 0.015
    impact.High = 0.015
    urgency.High = 0.940
  alpha*z = 1.477; alpha*z^2 = 147.740
  Нормированный вес = 0.012; вклад WA = 1.244; вклад в RMS^2 = 124.379
Сумма alpha = 1.188
Сумма alpha*z = 87.991
Сумма alpha*z^2 = 6815.281
Priority (WA) = 74.078
Priority (RMS) = 75.747

Инцидент: INC-008
Impact = 80.000; Urgency = 5.000
Операции: minmax
Фаззификация:
  impact.Low = 0.002
  impact.Medium = 0.317
  impact.High = 0.646
  urgency.Low = 0.083
  urgency.Medium = 1.000
  urgency.High = 0.115
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.002; z = 0.000
  (impact.Low И urgency.Low) = 0.002
    impact.Low = 0.002
    urgency.Low = 0.083
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.002; z = 25.000
  (impact.Low И urgency.Medium) = 0.002
    impact.Low = 0.002
    urgency.Medium = 1.000
  alpha*z = 0.043; alpha*z^2 = 1.079
  Нормированный вес = 0.001; вклад WA = 0.035; вклад в RMS^2 = 0.865
R3: активно; alpha = 0.083; z = 30.000
  (impact.Medium И urgency.Low) = 0.083
    impact.Medium = 0.317
    urgency.Low = 0.083
  alpha*z = 2.495; alpha*z^2 = 74.855
  Нормированный вес = 0.067; вклад WA = 2.000; вклад в RMS^2 = 59.988
R4: активно; alpha = 0.317; z = 50.000
  (impact.Medium И urgency.Medium) = 0.317
    impact.Medium = 0.317
    urgency.Medium = 1.000
  alpha*z = 15.866; alpha*z^2 = 793.302
  Нормированный вес = 0.254; вклад WA = 12.715; вклад в RMS^2 = 635.739
R5: активно; alpha = 0.083; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.083
    (impact.Low И urgency.High) = 0.002
      impact.Low = 0.002
      urgency.High = 0.115
    (impact.High И urgency.Low) = 0.083
      impact.High = 0.646
      urgency.Low = 0.083
  alpha*z = 4.741; alpha*z^2 = 270.228
  Нормированный вес = 0.067; вклад WA = 3.799; вклад в RMS^2 = 216.556
R6: активно; alpha = 0.646; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.646
    (impact.Medium И urgency.High) = 0.115
      impact.Medium = 0.317
      urgency.High = 0.115
    (impact.High И urgency.Medium) = 0.646
      impact.High = 0.646
      urgency.Medium = 1.000
  alpha*z = 52.944; alpha*z^2 = 4341.393
  Нормированный вес = 0.517; вклад WA = 42.428; вклад в RMS^2 = 3479.121
R7: активно; alpha = 0.115; z = 100.000
  (impact.High И urgency.High) = 0.115
    impact.High = 0.646
    urgency.High = 0.115
  alpha*z = 11.507; alpha*z^2 = 1150.667
  Нормированный вес = 0.092; вклад WA = 9.221; вклад в RMS^2 = 922.126
Сумма alpha = 1.248
Сумма alpha*z = 87.596
Сумма alpha*z^2 = 6631.525
Priority (WA) = 70.198
Priority (RMS) = 72.900

Инцидент: INC-009
Impact = 35.000; Urgency = 9.000
Операции: minmax
Фаззификация:
  impact.Low = 0.277
  impact.Medium = 0.751
  impact.High = 0.008
  urgency.Low = 0.001
  urgency.Medium = 0.059
  urgency.High = 0.940
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.001; z = 0.000
  (impact.Low И urgency.Low) = 0.001
    impact.Low = 0.277
    urgency.Low = 0.001
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.001; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.059; z = 25.000
  (impact.Low И urgency.Medium) = 0.059
    impact.Low = 0.277
    urgency.Medium = 0.059
  alpha*z = 1.471; alpha*z^2 = 36.765
  Нормированный вес = 0.051; вклад WA = 1.274; вклад в RMS^2 = 31.839
R3: активно; alpha = 0.001; z = 30.000
  (impact.Medium И urgency.Low) = 0.001
    impact.Medium = 0.751
    urgency.Low = 0.001
  alpha*z = 0.022; alpha*z^2 = 0.671
  Нормированный вес = 0.001; вклад WA = 0.019; вклад в RMS^2 = 0.581
R4: активно; alpha = 0.059; z = 50.000
  (impact.Medium И urgency.Medium) = 0.059
    impact.Medium = 0.751
    urgency.Medium = 0.059
  alpha*z = 2.941; alpha*z^2 = 147.059
  Нормированный вес = 0.051; вклад WA = 2.547; вклад в RMS^2 = 127.354
R5: активно; alpha = 0.277; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.277
    (impact.Low И urgency.High) = 0.277
      impact.Low = 0.277
      urgency.High = 0.940
    (impact.High И urgency.Low) = 0.001
      impact.High = 0.008
      urgency.Low = 0.001
  alpha*z = 15.782; alpha*z^2 = 899.577
  Нормированный вес = 0.240; вклад WA = 13.667; вклад в RMS^2 = 779.043
R6: активно; alpha = 0.751; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.751
    (impact.Medium И urgency.High) = 0.751
      impact.Medium = 0.751
      urgency.High = 0.940
    (impact.High И urgency.Medium) = 0.008
      impact.High = 0.008
      urgency.Medium = 0.059
  alpha*z = 61.544; alpha*z^2 = 5046.640
  Нормированный вес = 0.650; вклад WA = 53.298; вклад в RMS^2 = 4370.440
R7: активно; alpha = 0.008; z = 100.000
  (impact.High И urgency.High) = 0.008
    impact.High = 0.008
    urgency.High = 0.940
  alpha*z = 0.816; alpha*z^2 = 81.626
  Нормированный вес = 0.007; вклад WA = 0.707; вклад в RMS^2 = 70.689
Сумма alpha = 1.155
Сумма alpha*z = 82.577
Сумма alpha*z^2 = 6212.338
Priority (WA) = 71.512
Priority (RMS) = 73.348

Инцидент: INC-010
Impact = 100.000; Urgency = 10.000
Операции: minmax
Фаззификация:
  impact.Low = 0.000
  impact.Medium = 0.041
  impact.High = 0.953
  urgency.Low = 0.000
  urgency.Medium = 0.025
  urgency.High = 0.981
Правила (активно, если alpha > 0 до округления):
R1: активно; alpha = 0.000; z = 0.000
  (impact.Low И urgency.Low) = 0.000
    impact.Low = 0.000
    urgency.Low = 0.000
  alpha*z = 0.000; alpha*z^2 = 0.000
  Нормированный вес = 0.000; вклад WA = 0.000; вклад в RMS^2 = 0.000
R2: активно; alpha = 0.000; z = 25.000
  (impact.Low И urgency.Medium) = 0.000
    impact.Low = 0.000
    urgency.Medium = 0.025
  alpha*z = 0.004; alpha*z^2 = 0.098
  Нормированный вес = 0.000; вклад WA = 0.004; вклад в RMS^2 = 0.096
R3: активно; alpha = 0.000; z = 30.000
  (impact.Medium И urgency.Low) = 0.000
    impact.Medium = 0.041
    urgency.Low = 0.000
  alpha*z = 0.007; alpha*z^2 = 0.202
  Нормированный вес = 0.000; вклад WA = 0.007; вклад в RMS^2 = 0.198
R4: активно; alpha = 0.025; z = 50.000
  (impact.Medium И urgency.Medium) = 0.025
    impact.Medium = 0.041
    urgency.Medium = 0.025
  alpha*z = 1.248; alpha*z^2 = 62.402
  Нормированный вес = 0.024; вклад WA = 1.224; вклад в RMS^2 = 61.207
R5: активно; alpha = 0.000; z = 57.000
  ((impact.Low И urgency.High) ИЛИ (impact.High И urgency.Low)) = 0.000
    (impact.Low И urgency.High) = 0.000
      impact.Low = 0.000
      urgency.High = 0.981
    (impact.High И urgency.Low) = 0.000
      impact.High = 0.953
      urgency.Low = 0.000
  alpha*z = 0.013; alpha*z^2 = 0.730
  Нормированный вес = 0.000; вклад WA = 0.013; вклад в RMS^2 = 0.716
R6: активно; alpha = 0.041; z = 82.000
  ((impact.Medium И urgency.High) ИЛИ (impact.High И urgency.Medium)) = 0.041
    (impact.Medium И urgency.High) = 0.041
      impact.Medium = 0.041
      urgency.High = 0.981
    (impact.High И urgency.Medium) = 0.025
      impact.High = 0.953
      urgency.Medium = 0.025
  alpha*z = 3.381; alpha*z^2 = 277.269
  Нормированный вес = 0.040; вклад WA = 3.317; вклад в RMS^2 = 271.957
R7: активно; alpha = 0.953; z = 100.000
  (impact.High И urgency.High) = 0.953
    impact.High = 0.953
    urgency.High = 0.981
  alpha*z = 95.257; alpha*z^2 = 9525.741
  Нормированный вес = 0.934; вклад WA = 93.432; вклад в RMS^2 = 9343.229
Сумма alpha = 1.020
Сумма alpha*z = 99.910
Сумма alpha*z^2 = 9866.444
Priority (WA) = 97.996
Priority (RMS) = 98.374

Рейтинг по WA (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 97.996 | 98.374 |
| 2 | INC-007 | 40.000 | 9.000 | 74.078 | 75.747 |
| 3 | INC-009 | 35.000 | 9.000 | 71.512 | 73.348 |
| 4 | INC-008 | 80.000 | 5.000 | 70.198 | 72.900 |
| 5 | INC-004 | 50.000 | 7.000 | 65.393 | 68.242 |
| 6 | INC-003 | 60.000 | 6.000 | 60.601 | 63.867 |
| 7 | INC-005 | 20.000 | 8.000 | 57.999 | 60.412 |
| 8 | INC-001 | 60.000 | 2.000 | 41.206 | 45.160 |
| 9 | INC-002 | 25.000 | 4.000 | 31.560 | 36.666 |
| 10 | INC-006 | 10.000 | 3.000 | 19.131 | 26.104 |

Рейтинг по RMS (при равенстве — порядок входных данных):
| Место | ID | Impact | Urgency | WA | RMS |
| --- | --- | --- | --- | --- | --- |
| 1 | INC-010 | 100.000 | 10.000 | 97.996 | 98.374 |
| 2 | INC-007 | 40.000 | 9.000 | 74.078 | 75.747 |
| 3 | INC-009 | 35.000 | 9.000 | 71.512 | 73.348 |
| 4 | INC-008 | 80.000 | 5.000 | 70.198 | 72.900 |
| 5 | INC-004 | 50.000 | 7.000 | 65.393 | 68.242 |
| 6 | INC-003 | 60.000 | 6.000 | 60.601 | 63.867 |
| 7 | INC-005 | 20.000 | 8.000 | 57.999 | 60.412 |
| 8 | INC-001 | 60.000 | 2.000 | 41.206 | 45.160 |
| 9 | INC-002 | 25.000 | 4.000 | 31.560 | 36.666 |
| 10 | INC-006 | 10.000 | 3.000 | 19.131 | 26.104 |
```
