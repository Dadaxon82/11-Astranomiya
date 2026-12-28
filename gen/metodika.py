"""Barcha mavzular uchun umumiy metodik jadvallar: 20 bosqich, Blum, 8 balli mezon (7-Fizika etalonidagi andoza, uch tilda)."""
BOSQICH = [
    ("Qiziqish uyg‘otish", "Пробуждение интереса", "Sparking interest"), ("Muammoli vaziyat", "Проблемная ситуация", "Problem situation"),
    ("O‘rganish maqsadi", "Цель обучения", "Learning objective"), ("Avvalgi bilimlar", "Опорные знания", "Prior knowledge"),
    ("Kuzatish va faraz", "Наблюдение и гипотеза", "Observation and prediction"), ("Tajriba va tadqiqot", "Опыт и исследование", "Experiment and investigation"),
    ("Ilmiy tushuntirish", "Научное объяснение", "Scientific explanation"), ("Matematik model", "Математическая модель", "Mathematical model"),
    ("Vizual model", "Визуальная модель", "Visual model"), ("Noto‘g‘ri tasavvurlar", "Ошибочные представления", "Misconceptions"),
    ("Hayotiy tatbiq", "Применение в жизни", "Real-life application"), ("Zamonaviy texnologiyalar", "Современные технологии", "Modern technology"),
    ("Fanlararo integratsiya", "Межпредметная интеграция", "Cross-curricular links"), ("Interaktiv simulyatsiya", "Интерактивная симуляция", "Interactive simulation"),
    ("Masalalar va mashqlar", "Задачи и упражнения", "Problems and exercises"), ("PISA va TIMSS yo‘nalishlari", "Направления PISA и TIMSS", "PISA and TIMSS approaches"),
    ("STEAM loyihasi", "STEAM-проект", "STEAM project"), ("Bilimlar xaritasi", "Карта знаний", "Knowledge map"),
    ("Refleksiya", "Рефлексия", "Reflection"), ("Baholash", "Оценивание", "Assessment")]
PISA = ("Vaziyatli mualliflik masalalari: ular rasmiy PISA yoki TIMSS savollari emas.", "Авторские ситуационные задачи: это не официальные вопросы PISA или TIMSS.", "Original context-based problems: these are not official PISA or TIMSS questions.")
BLUM = [("Eslash", "Запоминание", "Remember"), ("Tushunish", "Понимание", "Understand"), ("Qo‘llash", "Применение", "Apply"), ("Tahlil qilish", "Анализ", "Analyse"), ("Baholash va tanlash", "Оценка и выбор", "Evaluate"), ("Yaratish", "Создание", "Create")]
MEZON = [[("Mezon", "Критерий", "Criterion"), ("2 ball", "2 балла", "2 marks"), ("1 ball", "1 балл", "1 mark"), ("0 ball", "0 баллов", "0 marks")],
    [("Faraz va reja", "Гипотеза и план", "Prediction and plan"), ("Faraz tekshiriladigan, faqat bitta shart o‘zgaradi", "Гипотеза проверяема, меняется только одно условие", "The prediction can be tested and only one condition changes"), ("Faraz bor, reja to‘liq emas", "Гипотеза есть, план неполный", "There is a prediction but the plan is incomplete"), ("Faraz yoki reja yo‘q", "Нет гипотезы или плана", "No prediction or plan")],
    [("O‘lchash jarayoni", "Процесс измерения", "Measuring"), ("Kamida uch marta, birligi bilan jadvalga yozilgan", "Не менее трёх раз, записано в таблицу с единицами", "At least three readings, tabulated with units"), ("Bir-ikki marta yoki birliksiz", "Один-два раза или без единиц", "One or two readings, or no units"), ("O‘lchov yo‘q", "Измерений нет", "No measurements")],
    [("Tahlil", "Анализ", "Analysis"), ("Hisob to‘g‘ri, xato manbasi ko‘rsatilgan", "Расчёт верен, указан источник погрешности", "Correct calculation and a source of error named"), ("Hisobda kichik xato bor", "Небольшая ошибка в расчёте", "A small mistake in the calculation"), ("Tahlil yo‘q", "Анализа нет", "No analysis")],
    [("Xulosa", "Вывод", "Conclusion"), ("Xulosa o‘lchangan sonlar bilan asoslangan", "Вывод подтверждён измеренными числами", "The conclusion is supported by measured numbers"), ("Xulosa bor, dalil yo‘q", "Вывод есть, доказательства нет", "There is a conclusion without evidence"), ("Xulosa yo‘q", "Вывода нет", "No conclusion")]]
BALL = ("Jami 8 ball. 7–8: mustaqil bajaradi, 4–6: rivojlanmoqda, 0–3: qo‘shimcha yordam kerak.", "Всего 8 баллов. 7–8: выполняет самостоятельно, 4–6: развивается, 0–3: нужна помощь.", "8 marks in total. 7–8: works independently, 4–6: developing, 0–3: needs more support.")
BILISH, QOLLASH, TAHLIL = ("bilish", "знание", "knowledge"), ("qo‘llash", "применение", "application"), ("tahlil", "анализ", "analysis")
