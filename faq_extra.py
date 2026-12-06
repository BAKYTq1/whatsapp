"""Дополнительный словарь бота: новые темы и синонимы к старым.

Как устроено то же самое, что в faq.py:
- "words": по каким словам узнать тему (русские/кыргызские — по началу слова, «ошибк» найдёт «ошибку»;
  латинские до 4 букв — только целым словом, длиннее — где угодно);
- "low": True — тема «слабая» (приветствие, болтовня): если в сообщении есть настоящий вопрос, ответим на него;
- "teacher": True — всегда звать учителя.

Чтобы добавить синоним к уже существующей теме из faq.py — впишите его в EXTRA_WORDS
под любым словом, которое уже есть в той теме.
"""

# ---------- Синонимы к темам из faq.py ----------
EXTRA_WORDS = {
    "салам": ["здорово", "хай", "hello", "салем", "салам алейкум", "кутман күн", "кутман таң", "кайырлуу кеч"],
    "рахмат": ["спс", "пасиб", "thanks", "thank you", "сагаа рахмат", "рахмат сага", "чоң рахмат сизге"],
    "картинка": ["фото", "фотограф", "изображение", "сүрөттү", "сүрөтү", "image", "picture", "картинку"],
    "css": ["цвет", "цвета", "color", "оформлен", "дизайн сайта", "стилдер"],
    "flex": ["флексбокс", "justify-content", "align-items", "justify", "flex-direction", "в ряд", "катарга тиз"],
    "grid": ["сетка", "сетку", "grid-template", "колонки", "мамычалар"],
    "адаптив": ["responsive", "респонсив", "адаптац", "мобилк", "телефонго ыңгайла", "под мобил"],
    "цикл": ["перебор", "перебрать", "итерац", "кайталап"],
    "функци": ["return", "аргумент", "параметр", "кайтар", "вызвать функци", "функцияны чакыр"],
    "ошибка": ["error", "не работает", "иштебей жатат", "иштебейт", "иштебей атат", "сломал", "сломалось",
               "баг", "bug", "не получается", "болбой жатат", "чыкпай жатат"],
    "usestate": ["хук", "hook", "hooks", "хуки"],
    "props": ["передать данные в компонент", "компонентке маалымат"],
    "localstorage": ["sessionstorage", "cookie", "куки"],
    "fetch": ["запрос на сервер", "серверге суроо", "данные с api", "api дан"],
    "pages": ["vercel", "netlify", "версел", "нетлифай", "github pages", "сайтты интернетке", "выложить сайт"],
    "vs code": ["visual studio code", "вс код", "вскоде"],
    "кто ты": ["сен кимсиң", "сен кимсин", "сен ким", "ким сен", "сиз кимсиз", "кимсиң", "кимсин", "бот кимсиң",
               "эмне кыла аласың", "эмне кыласың", "who are you"],
    "live server": ["лайф сервер", "лайфсервер", "лайв", "лайф серв", "liveserver", "go live", "жыйынтыгын көр",
                    "натыйжасын көр", "результат кода", "как увидеть сайт", "сайтты көр"],
    "npm": ["пакет", "package.json", "библиотек", "китепкана"],
    "git": ["гитке", "гитти"],
    "javascript": ["яваскрипт", "джс", "жээс"],
    "react": ["реактта", "реактте"],
    "кыйын": ["не получается понять", "башым катты", "мээм иштебей"],
    "төлөм": ["төлө", "оплатить", "оплачу", "карта менен төлө", "наличн", "накталай", "сколько стоит", "канча турат курс"],
    "dom": ["кнопка не работает", "не работает кнопка", "баскыч иштебей", "кнопка не нажимается", "кнопка не реагир"],
}

# ---------- Новые темы ----------
EXTRA_RULES = [
    # ===== Болтовня =====
    {
        "words": ["до встречи", "всем пока", "ну пока", "кош бол", "кош болуңуз", "сау бол", "сау болуңуз", "до свидания", "көрүшкөнчө", "bye"],
        "low": True,
        "answer": "Сау болуңуз! 👋 Суроо пайда болсо — каалаган убакта жазыңыз.",
    },
    {
        "words": ["как дела", "как ты", "кандай жатасың", "кандай жатасыз", "иштер кандай", "эмне кылып жатасың"],
        "low": True,
        "answer": "Жакшы, рахмат! 🙂 Сизге окуу боюнча жардам берүүгө даярмын — суроону жазыңыз.",
    },
    {
        "words": ["кечиресиз", "кечир", "извините", "извини", "простите", "прости", "sorry"],
        "low": True,
        "answer": "Эч нерсе эмес 🙂 Суроону жаза бериңиз.",
    },

    # ===== JavaScript: синтаксис =====
    {
        "words": ["стрелочн", "arrow function", "arrow", "жебе функция"],
        "answer": "Жебе функция (arrow function) — функциянын кыска жазылышы:\n"
                  "```function sum(a, b) { return a + b }\n// ушул эле:\nconst sum = (a, b) => a + b\n"
                  "const hello = name => `Салам, ${name}`\nconst log = () => { console.log('бир нече сап') }```\n"
                  "Бир сап болсо `return` жана `{}` кереги жок. Өзүнүн `this`'и жок.",
    },
    {
        "words": ["деструктур", "destructur", "spread", "три точки", "үч чекит", "...arr", "...obj"],
        "answer": "Деструктуризация — объект/массивден маанилерди бир саптан алуу:\n"
                  "```const user = { name: 'Айбек', age: 17 }\nconst { name, age } = user\n"
                  "const [first, second] = [10, 20]```\n"
                  "*Spread* `...` — көчүрүү жана бириктирүү:\n"
                  "```const a = [1, 2]\nconst b = [...a, 3]        // [1, 2, 3]\nconst u2 = { ...user, age: 18 }```",
    },
    {
        "words": ["import", "export", "импортир", "экспортир", "модул", "module", "export default", "импорт", "экспорт"],
        "answer": "Модулдар — кодду файлдарга бөлүү:\n"
                  "```// math.js\nexport const sum = (a, b) => a + b\nexport default function hello() {}\n\n"
                  "// main.js\nimport hello, { sum } from './math.js'```\n"
                  "`export default` — файлда бирөө гана, `{}`сиз импорттолот. Кадимки HTML'де: "
                  "`<script type=\"module\" src=\"main.js\">`.",
    },
    {
        "words": ["замыкан", "closure", "клоужер"],
        "answer": "*Замыкание (closure)* — функция өзү түзүлгөн жердеги өзгөрмөлөрдү «эстеп» калат:\n"
                  "```function counter() {\n  let count = 0\n  return () => ++count\n}\nconst next = counter()\n"
                  "next() // 1\nnext() // 2```\n`count` сырттан көрүнбөйт, бирок ички функция аны колдоно берет.",
    },
    {
        "words": ["hoisting", "хойстинг", "поднятие", "всплытие переменн"],
        "answer": "*Hoisting* — JS `var` жана `function` жарыяларын файлдын башына «көтөрөт»:\n"
                  "```sayHi()               // иштейт\nfunction sayHi() {}\nconsole.log(x)      // undefined\nvar x = 5\n"
                  "console.log(y)      // ReferenceError\nlet y = 5```\n`let`/`const` жарыяланганга чейин колдонулбайт — ошондуктан алар коопсуз.",
    },
    {
        "words": ["event", "событи", "окуя", "e.target", "всплытие событ", "stoppropagation", "делегирован"],
        "answer": "Окуя (event) — колдонуучунун аракети: click, input, submit, keydown.\n"
                  "```btn.addEventListener('click', (e) => {\n  console.log(e.target)   // эмне басылды\n})```\n"
                  "Окуя ичкиден сыртка «чыгат» (всплытие). Токтотуу: `e.stopPropagation()`. "
                  "Көп баскыч болсо — бир ата-элементке угуучу илип, `e.target`ти текшериңиз (делегирование).",
    },
    {
        "words": ["split", "join", "slice", "substring", "includes", "trim", "touppercase", "tolowercase",
                  "методы строк", "сап методдору", "replace"],
        "answer": "Сап (string) методдору:\n"
                  "```const s = '  Salam Dunyo  '\ns.trim()            // 'Salam Dunyo'\ns.toUpperCase()     // '  SALAM DUNYO  '\n"
                  "s.includes('Salam') // true\n'a,b,c'.split(',')  // ['a','b','c']\n['a','b'].join('-') // 'a-b'\n"
                  "'Salam'.slice(0, 3) // 'Sal'\n'cat'.replace('c', 'b') // 'bat'```",
    },
    {
        "words": ["parseint", "parsefloat", "tofixed", "nan", "в число", "строку в число", "санга айлант",
                  "сан кылып", "number("],
        "answer": "Сапты санга айлантуу:\n"
                  "```Number('42')       // 42\nparseInt('42px')   // 42\nparseFloat('3.14') // 3.14\n"
                  "+input.value        // кыска жолу\n(3.14159).toFixed(2) // '3.14'```\n"
                  "*NaN* — «сан эмес»: `Number('салам')`. Текшерүү: `Number.isNaN(x)`.\n"
                  "Эскертүү: input'тан келген маани дайыма сап — кошуудан мурун санга айлантыңыз.",
    },
    {
        "words": ["undefined", "null", "андефайнд"],
        "answer": "*undefined* — маани берилген эмес: `let x; // undefined`.\n"
                  "*null* — «атайын бош» деп өзүбүз койгон маани: `let user = null`.\n"
                  "Көп кездешкен ката: `Cannot read properties of undefined` — объект али жок (мисалы, fetch бүтө элек). "
                  "Текшерүү: `user?.name` (optional chaining).",
    },
    {
        "words": ["new date", "дата", "дату", "датасы", "текущую дату", "текущая дата", "текущее время", "учурдагы убакыт", "getfullyear", "тек убакыт", "часы на сайт"],
        "answer": "Дата жана убакыт:\n"
                  "```const now = new Date()\nnow.getFullYear()   // 2026\nnow.getHours()      // саат\n"
                  "now.toLocaleDateString('ru-RU') // '06.12.2026'\nnow.toLocaleTimeString('ru-RU') // '13:55:00'```\n"
                  "Саатты жаңыртып туруу: `setInterval(() => { el.textContent = new Date().toLocaleTimeString() }, 1000)`.",
    },
    {
        "words": ["createelement", "appendchild", "append", "создать элемент", "добавить элемент", "элемент жаса",
                  "элемент кош", "remove()"],
        "answer": "JS менен элемент түзүү жана кошуу:\n"
                  "```const li = document.createElement('li')\nli.textContent = 'Жаңы пункт'\nli.classList.add('item')\n"
                  "document.querySelector('ul').append(li)\n\nli.remove()   // өчүрүү```",
    },
    {
        "words": ["keydown", "keyup", "клавиш", "enter басса", "нажатие enter", "нажать enter", "баскычтоп"],
        "answer": "Клавиатура окуялары:\n"
                  "```document.addEventListener('keydown', (e) => {\n  if (e.key === 'Enter') console.log('Enter басылды')\n"
                  "  if (e.key === 'Escape') closeModal()\n})```\n`e.key` — кайсы баскыч: 'Enter', 'a', 'ArrowUp'…",
    },
    {
        "words": ["regex", "regexp", "регуляр", "регулярк"],
        "answer": "Регулярдык туюнтма (RegExp) — тексттен үлгү издөө:\n"
                  "```/^\\d+$/.test('123')        // true — бир гана цифралар\n/\\S+@\\S+\\.\\S+/.test(email) // email'ге окшошпу\n"
                  "'a1b2'.replace(/\\d/g, '')   // 'ab'```\nТекшерип көрүү: *regex101.com*.",
    },

    # ===== Готовые элементы сайта =====
    {
        "words": ["модал", "modal", "попап", "popup", "всплывающее окно", "калкып чыгуучу"],
        "answer": "Модалдык терезе:\n"
                  "```<div class=\"modal\" id=\"modal\">\n  <div class=\"modal-box\">Текст <button id=\"close\">×</button></div>\n</div>```\n"
                  "```.modal { display: none; position: fixed; inset: 0; background: rgba(0,0,0,.5);\n"
                  "         justify-content: center; align-items: center; }\n.modal.open { display: flex; }```\n"
                  "```openBtn.onclick = () => modal.classList.add('open')\nclose.onclick = () => modal.classList.remove('open')```",
    },
    {
        "words": ["слайдер", "slider", "карусел", "carousel", "swiper", "свайпер"],
        "answer": "Слайдер жасоонун эң оңой жолу — *Swiper* китепканасы (swiperjs.com): даяр, телефондо да иштейт.\n"
                  "Өзүңүз жазсаңыз:\n```let i = 0\nconst slides = document.querySelectorAll('.slide')\n"
                  "function show(n) {\n  slides.forEach(s => s.classList.remove('active'))\n  i = (n + slides.length) % slides.length\n"
                  "  slides[i].classList.add('active')\n}\nnext.onclick = () => show(i + 1)\nprev.onclick = () => show(i - 1)```",
    },
    {
        "words": ["темная тема", "тёмная тема", "dark mode", "darkmode", "караңгы тема", "день ночь", "ночной режим", "күн түн"],
        "answer": "Караңгы тема:\n"
                  "```:root { --bg: #fff; --text: #111; }\nbody.dark { --bg: #111; --text: #eee; }\n"
                  "body { background: var(--bg); color: var(--text); }```\n"
                  "```btn.onclick = () => {\n  document.body.classList.toggle('dark')\n"
                  "  localStorage.setItem('theme', document.body.classList.contains('dark') ? 'dark' : 'light')\n}\n"
                  "if (localStorage.getItem('theme') === 'dark') document.body.classList.add('dark')```",
    },
    {
        "words": ["карта", "google maps", "гугл карт", "2gis", "2гис", "картаны кош", "карту на сайт"],
        "answer": "Сайтка карта кошуу: Google Maps'те жерди ачып → *Бөлүшүү (Share)* → *Embed a map* → "
                  "`<iframe …>` кодун көчүрүп HTML'ге коюңуз. Туурасын CSS менен: `iframe { width: 100%; height: 400px; border: 0; }`.",
    },
    {
        "words": ["иконк", "иконки", "иконку", "подключ", "icon", "font awesome", "fontawesome", "сөлөкөт", "значок"],
        "answer": "Иконкалар:\n• *Font Awesome* — fontawesome.com, `<head>`ке CDN шилтемесин кошуп: `<i class=\"fa-solid fa-house\"></i>`\n"
                  "• React'те: `npm i react-icons` → `import { FaHome } from 'react-icons/fa'`\n• Же SVG'ни түз эле HTML'ге коюңуз.",
    },
    {
        "words": ["audio", "аудио", "музыка", "звук", "mp3"],
        "answer": "Аудио кошуу:\n```<audio src=\"music.mp3\" controls></audio>```\n"
                  "JS менен: `const a = new Audio('click.mp3'); a.play()` — браузер үндү колдонуучу бир нерсе баскандан кийин гана ойнотот.",
    },
    {
        "words": ["select", "textarea", "checkbox", "radio", "чекбокс", "выпадающий список", "ачылуучу тизме", "радио кнопк"],
        "answer": "Форманын башка элементтери:\n"
                  "```<select name=\"city\">\n  <option value=\"bishkek\">Бишкек</option>\n  <option value=\"osh\">Ош</option>\n</select>\n"
                  "<textarea name=\"msg\" rows=\"4\"></textarea>\n<label><input type=\"checkbox\" name=\"agree\"> Макулмун</label>\n"
                  "<label><input type=\"radio\" name=\"g\" value=\"m\"> Эркек</label>```\n"
                  "JS'те: `select.value`, `checkbox.checked`.",
    },

    # ===== CSS =====
    {
        "words": ["css переменн", "переменные css", "var(--", "custom propert", ":root"],
        "answer": "CSS өзгөрмөлөрү — түстөрдү бир жерде сактоо:\n"
                  "```:root {\n  --main: #4f46e5;\n  --radius: 12px;\n}\n.btn { background: var(--main); border-radius: var(--radius); }```\n"
                  "Түстү бир жерден өзгөртсөңүз — бүт сайтта өзгөрөт.",
    },
    {
        "words": ["псевдо", "::before", "::after", "nth-child", "first-child", "last-child", ":focus"],
        "answer": "Псевдо-класстар жана псевдо-элементтер:\n"
                  "```a:hover { color: red; }            /* чычкан үстүндө */\ninput:focus { outline: 2px solid blue; }\n"
                  "li:nth-child(2n) { background: #eee; } /* жуптары */\nli:first-child { font-weight: bold; }\n"
                  ".title::before { content: '★ '; }     /* алдына кошуу */```\n`::before`/`::after` үчүн `content` милдеттүү.",
    },
    {
        "words": ["opacity", "прозрачн", "тунук", "rgba"],
        "answer": "Тунуктук:\n```.box { opacity: 0.5; }                  /* ичиндегилер баары тунук */\n"
                  ".box { background: rgba(0, 0, 0, 0.5); } /* фон гана тунук */```",
    },
    {
        "words": ["overflow", "скролл", "прокрутк", "scroll", "сыйбай", "вылазит", "вылезает", "чыгып кетти"],
        "answer": "Мазмун сыйбай калса:\n```.box { overflow: auto; }     /* керек болсо скролл */\n.box { overflow: hidden; }   /* ашыгын жашыруу */\n"
                  "body { overflow-x: hidden; } /* туурасынан скролл жоголсун */```\n"
                  "Туурасынан скролл чыкса — кайсы элемент кенен экенин DevTools'тон издеңиз (көбүнчө `width: 100vw` же чоң сүрөт). "
                  "Жумшак скролл: `html { scroll-behavior: smooth; }`",
    },
    {
        "words": ["cursor", "курсор", "указатель"],
        "answer": "Чычкандын көрүнүшү: `.btn { cursor: pointer; }` — кол белгиси. Башкалары: `default`, `text`, `not-allowed`, `grab`.",
    },
    {
        "words": ["object-fit", "сүрөт созулуп", "картинка растягив", "картинка сжимает", "сүрөт кысылып"],
        "answer": "Сүрөт созулбасын десеңиз:\n```img { width: 100%; height: 250px; object-fit: cover; }```\n"
                  "`cover` — толтурат, ашыгын кесет; `contain` — толук көрсөтөт, бош орун калышы мүмкүн.",
    },
    {
        "words": ["градиент", "gradient"],
        "answer": "Градиент:\n```.box { background: linear-gradient(90deg, #4f46e5, #ec4899); }\n"
                  ".text { background: linear-gradient(90deg, red, blue); -webkit-background-clip: text; color: transparent; }```",
    },
    {
        "words": ["sass", "scss", "сасс"],
        "answer": "*SCSS* — CSS'тин кеңейтилген түрү: ичине жазуу (nesting), өзгөрмөлөр. Vite'те: `npm i -D sass` "
                  "→ `style.scss` файлын импорттоңуз.\n```$main: #4f46e5;\n.card {\n  color: $main;\n  &:hover { opacity: .8; }\n  .title { font-size: 20px; }\n}```",
    },
    {
        "words": ["favicon", "фавикон", "иконка сайта", "иконка вкладки", "meta", "seo", "сео"],
        "answer": "`<head>` ичине:\n```<title>Менин сайтым</title>\n<meta name=\"description\" content=\"Сайт жөнүндө кыскача\">\n"
                  "<link rel=\"icon\" href=\"favicon.png\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">```\n"
                  "`viewport` жок болсо телефондо сайт кичинекей көрүнөт.",
    },
    {
        "words": ["путь к файлу", "путь к картинк", "путь до", "файлдын жолу", "не находит файл", "картинка не отображ",
                  "сүрөт чыкпай", "картинка не видна", "img не работает", "../"],
        "answer": "Сүрөт же файл чыкпаса — көбүнчө жол (path) туура эмес:\n"
                  "• `img/cat.jpg` — учурдагы папкадагы *img* папкасынан\n• `../img/cat.jpg` — бир папка жогору чыгып\n"
                  "• `/img/cat.jpg` — сайттын тамырынан (Vite'те *public* папкасы)\n"
                  "Текшериңиз: файлдын аты так ошондойбу (чоң/кичине тамга, .jpg/.png), F12 → Console'до 404 катасы барбы.",
    },

    # ===== Инструменты =====
    {
        "words": ["devtools", "инструменты разработчика", "f12", "inspect", "просмотреть код", "кодду кара"],
        "answer": "*DevTools* — F12 (Mac: Cmd+Option+I):\n• *Elements* — HTML/CSS'ти көрүп, түз эле өзгөртүп көрүү\n"
                  "• *Console* — JS каталары жана console.log\n• *Network* — серверге суроолор (fetch)\n"
                  "• Телефон белгиси (Ctrl+Shift+M) — сайтты телефондо кандай көрүнөрүн текшерүү",
    },
    {
        "words": ["emmet", "эммет", "быстро писать html", "тез жазуу"],
        "answer": "*Emmet* — VS Code'до кодду тез жазуу (жазып, Tab басыңыз):\n"
                  "`!` → HTML шаблону\n`ul>li*3` → 3 пункттуу тизме\n`.card>h2+p` → div.card ичинде h2 жана p\n`a[href=#]` → шилтеме",
    },
    {
        "words": ["prettier", "форматир", "автоформат", "код кийшык", "кодду тегиздө"],
        "answer": "Кодду тегиздөө: VS Code'го *Prettier* кеңейтүүсүн орнотуп → Settings → *Format On Save* ✅. "
                  "Же Shift+Alt+F басыңыз.",
    },

    # ===== React =====
    {
        "words": ["react router", "router", "роутер", "маршрут", "usenavigate", "react-router", "страницы в react", "беттер react"],
        "answer": "React'те беттер — *React Router*: `npm i react-router-dom`\n"
                  "```import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'\n\n<BrowserRouter>\n"
                  "  <Link to=\"/about\">Биз жөнүндө</Link>\n  <Routes>\n    <Route path=\"/\" element={<Home />} />\n"
                  "    <Route path=\"/about\" element={<About />} />\n  </Routes>\n</BrowserRouter>```\n"
                  "Код менен өтүү: `const navigate = useNavigate(); navigate('/about')`.",
    },
    {
        "words": ["useref"],
        "answer": "*useRef* — DOM элементке түз жетүү же кайра рендер кылбай маани сактоо:\n"
                  "```const inputRef = useRef(null)\n<input ref={inputRef} />\n<button onClick={() => inputRef.current.focus()}>Фокус</button>```",
    },
    {
        "words": ["usecontext", "context", "контекст", "createcontext", "prop drilling"],
        "answer": "*useContext* — маалыматты props'суз көп компонентке берүү:\n"
                  "```const ThemeContext = createContext()\n\n<ThemeContext.Provider value={theme}>\n  <App />\n</ThemeContext.Provider>\n\n"
                  "// каалаган компонентте:\nconst theme = useContext(ThemeContext)```\nЧоң долбоордо ордуна Redux колдонулат.",
    },
    {
        "words": ["usememo", "usecallback", "мемоизац", "react.memo"],
        "answer": "*useMemo* — оор эсептин жыйынтыгын сактайт, *useCallback* — функцияны сактайт; "
                  "тизмедеги маани өзгөрмөйүнчө кайра эсептелбейт:\n"
                  "```const total = useMemo(() => items.reduce((s, i) => s + i.price, 0), [items])\n"
                  "const onAdd = useCallback(() => setCount(c => c + 1), [])```\nКичине долбоордо көбүнчө кереги жок.",
    },
    {
        "words": ["onchange", "инпут в react", "input в react", "форма в react", "controlled", "react форма", "react'те форма"],
        "answer": "React'те форма (controlled input):\n"
                  "```const [name, setName] = useState('')\n\n<form onSubmit={(e) => { e.preventDefault(); console.log(name) }}>\n"
                  "  <input value={name} onChange={(e) => setName(e.target.value)} />\n  <button>Жөнөтүү</button>\n</form>```",
    },
    {
        "words": ["условный рендер", "тернар", "ternary", "показать если", "шарт менен көрсөт"],
        "answer": "Шарт менен көрсөтүү (React):\n"
                  "```{isLoggedIn ? <Profile /> : <Login />}\n{error && <p className=\"error\">{error}</p>}\n"
                  "{items.length === 0 && <p>Тизме бош</p>}```",
    },
    {
        "words": ["vite", "вайт", "create react app", "создать проект", "npm create", "долбоор түз", "новый проект react",
                  "react проект"],
        "answer": "Жаңы React долбоору (Vite):\n```npm create vite@latest my-app -- --template react\ncd my-app\nnpm install\nnpm run dev```\n"
                  "Браузерде *localhost:5173* ачылат. Чыгаруу (деплой) үчүн: `npm run build` → *dist* папкасы.",
    },
    {
        "words": ["npm run dev", "npm start", "npm не", "is not recognized", "не является внутренней", "eresolve",
                  "module not found", "cannot find module", "npm ката", "npm error", "npm err"],
        "answer": "npm каталары:\n• *'npm' is not recognized* — Node.js орнотулган эмес же VS Code'ду кайра ачыңыз (nodejs.org, LTS).\n"
                  "• *Cannot find module / Module not found* — `npm install` кылыңыз; импорттогу жол жана файлдын аты туурабы.\n"
                  "• *ERESOLVE* — `npm install --legacy-peer-deps`.\n"
                  "• *Missing script: dev* — package.json'догу `scripts` бөлүгүн караңыз (`npm start` болушу мүмкүн).\n"
                  "Ката текстин толук жибериңиз — так айтып берем.",
    },
    {
        "words": [".env", "env", "переменные окружения", "api key", "ключ api", "import.meta.env", "апи ключ"],
        "answer": "Сырдуу маанилер (API ачкычтар) — *.env* файлга:\n```# .env\nVITE_API_URL=https://api.example.com```\n"
                  "Vite'те: `import.meta.env.VITE_API_URL` (аты *VITE_* менен башталышы керек).\n"
                  "*.env*'ти `.gitignore`ге кошуңуз, Vercel'де — Settings → Environment Variables. "
                  "Эскертүү: фронтенддеги ачкычты баары көрө алат, чыныгы сырды серверде гана сактаңыз.",
    },
    {
        "words": ["axios", "аксиос"],
        "answer": "*axios* — fetch'тин ыңгайлуу түрү: `npm i axios`\n"
                  "```import axios from 'axios'\nconst { data } = await axios.get('https://api.example.com/users')\n"
                  "await axios.post('/api/users', { name: 'Айбек' })```\nJSON'ду өзү айлантат, ката болсо catch'ке түшөт.",
    },
    {
        "words": ["typescript", "тайпскрипт", "тайп скрипт"],
        "answer": "*TypeScript* — типтери бар JavaScript: каталар код иштегенге чейин көрүнөт.\n"
                  "```function sum(a: number, b: number): number { return a + b }\ninterface User { name: string; age?: number }```\n"
                  "Vite'те: `npm create vite@latest -- --template react-ts`. Адегенде JS'ти жакшы билип алыңыз.",
    },

    # ===== Backend =====
    {
        "words": ["get запрос", "post запрос", "http", "rest", "методы http", "put запрос", "delete запрос", "статус код",
                  "ошибка 404", "404 not found", "ошибка 500", "запросы get"],
        "answer": "HTTP методдору: *GET* — алуу, *POST* — түзүү, *PUT/PATCH* — өзгөртүү, *DELETE* — өчүрүү.\n"
                  "Статус коддор: *200* ок, *201* түзүлдү, *400* туура эмес суроо, *401* кирүү керек, *403* тыюу салынган, "
                  "*404* табылган жок, *500* сервердин катасы.\n"
                  "```fetch('/api/users', {\n  method: 'POST',\n  headers: { 'Content-Type': 'application/json' },\n"
                  "  body: JSON.stringify({ name: 'Айбек' })\n})```",
    },
    {
        "words": ["cors", "корс", "blocked by cors", "access-control-allow-origin"],
        "answer": "*CORS* катасы — сервер башка доменден суроо алууга уруксат бербейт. Оңдоо *серверде*:\n"
                  "```// Express\nimport cors from 'cors'\napp.use(cors())```\n"
                  "Сервер сиздики болбосо — Vite'те proxy колдонуңуз (vite.config.js → `server.proxy`).",
    },
    {
        "words": ["express", "экспресс", "сервер на node", "server.js", "app.get", "app.listen", "node сервер", "бэкенд жаса"],
        "answer": "Node.js + Express сервери: `npm i express cors`\n"
                  "```import express from 'express'\nimport cors from 'cors'\nconst app = express()\napp.use(cors())\napp.use(express.json())\n\n"
                  "app.get('/api/users', (req, res) => res.json([{ name: 'Айбек' }]))\n"
                  "app.post('/api/users', (req, res) => res.status(201).json(req.body))\n\napp.listen(3000, () => console.log('http://localhost:3000'))```\n"
                  "package.json'го `\"type\": \"module\"` кошуңуз.",
    },
    {
        "words": ["база данных", "базу данных", "маалымат базасы", "database", "mongodb", "монго", "mongoose", "sql",
                  "postgres", "mysql", "firebase", "файрбейс", "supabase", "супабейс", "бд"],
        "answer": "Маалымат базасы — маалыматты туруктуу сактоо үчүн:\n"
                  "• *Firebase* / *Supabase* — серверсиз, фронтенддан түз колдонсо болот (баштагандарга эң оңой)\n"
                  "• *MongoDB* + Mongoose — Node/Express менен (JSON сыяктуу документтер)\n"
                  "• *PostgreSQL / MySQL* — SQL таблицалар\n"
                  "Окуу долбоору үчүн Firebase же Supabase сунуштайм: катталуу (auth) да даяр.",
    },
    {
        "words": ["авторизац", "аутентификац", "jwt", "токен", "логин", "login", "регистрац", "регистрация и вход", "кирүү жана катталуу",
                  "войти через google", "google менен кир"],
        "answer": "Каттоо/кирүү (auth) жасоонун эң оңой жолу — *Firebase Authentication* же *Supabase Auth*: "
                  "email+сырсөз, Google менен кирүү даяр.\n"
                  "```import { getAuth, signInWithEmailAndPassword } from 'firebase/auth'\n"
                  "await signInWithEmailAndPassword(getAuth(), email, password)```\n"
                  "Өз серверде — *JWT*: кирүүдө сервер токен берет, ар бир суроодо `Authorization: Bearer <token>` жөнөтүлөт. "
                  "Сырсөздү эч качан ачык сактабаңыз (bcrypt).",
    },

    # ===== Git, дополнительно =====
    {
        "words": ["git init", "git add", "remote add", "первый пуш", "репозиторий создать", "репо түз", "жаңы репо"],
        "answer": "Долбоорду GitHub'ка биринчи жолу жүктөө:\n"
                  "```git init\ngit add .\ngit commit -m \"first commit\"\ngit branch -M main\n"
                  "git remote add origin https://github.com/USERNAME/REPO.git\ngit push -u origin main```\n"
                  "Кийинки жолу: `git add .` → `git commit -m \"...\"` → `git push`.",
    },
    {
        "words": ["git reset", "revert", "отменить коммит", "коммитти артка", "откатить", "вернуть файл", "артка кайтар",
                  "restore"],
        "answer": "Артка кайтаруу:\n"
                  "```git restore file.js        # файлдагы сакталбаган өзгөрүүлөрдү жокко чыгаруу\n"
                  "git reset --soft HEAD~1      # акыркы коммитти жокко чыгаруу (өзгөрүүлөр калат)\n"
                  "git revert <hash>            # push болгон коммитти коопсуз жокко чыгаруу```\n"
                  "`git reset --hard` — өзгөрүүлөрдү биротоло өчүрөт, абайлаңыз.",
    },

    # ===== HTML: заголовки и абзацы =====
    {
        "words": ["h1", "h2", "h3", "h4", "h5", "h6", "заголов", "аталыш тег", "аталышты", "heading"],
        "answer": "*h1–h6* — бул аталыштар (заголовки). h1 — эң чоң жана эң маанилүү, h6 — эң кичине:\n"
                  "```<h1>Башкы аталыш</h1>\n<h2>Бөлүмдүн аталышы</h2>\n<p>Кадимки текст — абзац</p>```\n"
                  "Бир баракта *h1* бирөө гана болушу керек. Өлчөмүн CSS менен өзгөртүңүз: `h1 { font-size: 40px; }`",
    },
    {
        "words": ["абзац", "paragraph", "<p>", "p тег", "br тег", "<br>", "жаңы сап", "перенос строки"],
        "answer": "*<p>* — абзац (кадимки текст), *<br>* — ошол эле абзацтын ичинде жаңы сап:\n"
                  "```<p>Биринчи абзац</p>\n<p>Экинчи абзац.<br>Бул жаңы саптан.</p>```\n"
                  "Абзацтардын ортосундагы аралыкты CSS'те `margin` менен өзгөртөсүз.",
    },

    # ===== Фронтенд: HTML =====
    {
        "words": ["meta тег", "meta tag", "<meta", "viewport", "meta viewport", "meta charset", "charset", "seo", "сео", "title тег", "description тег"],
        "answer": "*<meta>* тегдер <head> ичинде жазылат — браузер жана Google үчүн маалымат:\n"
                  "```<meta charset=\"UTF-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n"
                  "<meta name=\"description\" content=\"Сайт жөнүндө кыскача\">\n<title>Барактын аталышы</title>```\n"
                  "viewport жок болсо, сайт телефондо кичинекей болуп көрүнөт. SEO үчүн: туура title, description, "
                  "бир h1, сүрөттөрдө alt.",
    },
    {
        "words": ["label", "лейбл", "label менен", "label и input", "for атрибут", "placeholder", "плейсхолдер", "required", "обязательное поле", "милдеттүү талаа",
                  "type=\"email\"", "type=email", "type=\"password\"", "валидац", "validation", "pattern"],
        "answer": "Форманын талааларын туура жазуу:\n"
                  "```<label for=\"email\">Email</label>\n<input id=\"email\" type=\"email\" placeholder=\"you@mail.com\" required>\n\n"
                  "<input type=\"password\" minlength=\"6\" required>\n<input type=\"tel\" pattern=\"[0-9]{9}\">```\n"
                  "*label* `for` аркылуу input'тун `id`'сине байланат. *required* — бош жөнөтүүгө болбойт. "
                  "Браузер өзү текшерет, JS'те кошумча текшерүү: `input.checkValidity()`.",
    },
    {
        "words": ["доступност", "accessibility", "a11y", "aria", "alt атрибут", "alt текст", "атрибут alt", "скринридер"],
        "answer": "*Доступность* — сайтты бардыгы колдоно алышы үчүн:\n• Ар бир <img>'де `alt=\"сүрөттүн сүрөттөмөсү\"`\n"
                  "• Баскыч үчүн <div> эмес, <button>\n• Input'тарга <label>\n• Текст менен фондун контрасты жетиштүү\n"
                  "• Сайтты Tab баскычы менен да башкарса болсун\n"
                  "Текшерүү: Chrome → F12 → *Lighthouse* → Accessibility.",
    },
    {
        "words": ["&nbsp", "nbsp", "спецсимвол", "html entit", "&copy", "&lt", "атайын белги"],
        "answer": "HTML'деги атайын белгилер:\n```&nbsp;  — бөлүнбөгөн боштук\n&lt; &gt; — < жана > белгилери\n"
                  "&copy;  — ©\n&amp;   — &```\nКодду бетке текст катары көрсөтүү үчүн < ордуна &lt; жазасыз.",
    },
    {
        "words": ["data-атрибут", "data атрибут", "data-id", "dataset", "data-", "getattribute", "setattribute", "атрибут"],
        "answer": "Атрибуттар менен иштөө:\n```<button data-id=\"5\" data-name=\"Айбек\">Сатып алуу</button>```\n"
                  "```const btn = document.querySelector(\"button\");\nbtn.dataset.id;            // \"5\"\n"
                  "btn.getAttribute(\"data-name\");  // \"Айбек\"\nbtn.setAttribute(\"disabled\", \"\");\n"
                  "btn.removeAttribute(\"disabled\");```",
    },
    {
        "words": ["кнопка не отправля", "страница обновля", "страница перезагруж", "барак жаңыр", "барак кайра жүктөл", "type=\"button\"", "type button", "type=button", "баскыч түрү"],
        "answer": "Форманын ичиндеги <button> демейки боюнча формаңызды *жөнөтөт* (type=\"submit\"), барак жаңырат.\n"
                  "```<button type=\"button\">Жөн гана баскыч</button>\n<button type=\"submit\">Жөнөтүү</button>```\n"
                  "Же JS'те: `form.addEventListener(\"submit\", e => e.preventDefault())`",
    },

    # ===== Фронтенд: CSS =====
    {
        "words": ["transform", "трансформ", "rotate", "scale", "translate", "айлант", "поворот", "повернуть", "увеличить при"],
        "answer": "*transform* — элементти жылдыруу, айлантуу, чоңойтуу:\n"
                  "```.card:hover {\n  transform: translateY(-5px) scale(1.05);\n}\n.icon {\n  transform: rotate(45deg);\n}```\n"
                  "Жумшак болушу үчүн элементке `transition: transform 0.3s;` кошуңуз.",
    },
    {
        "words": ["@keyframes", "анимацию", "анимация сделать", "анимация жаса", "animation-duration", "бесконечн анимац", "infinite"],
        "answer": "Өзүңүздүн анимацияңыз — @keyframes менен:\n"
                  "```@keyframes pulse {\n  0%   { transform: scale(1); }\n  50%  { transform: scale(1.1); }\n"
                  "  100% { transform: scale(1); }\n}\n.btn {\n  animation: pulse 1.5s ease-in-out infinite;\n}```\n"
                  "infinite — токтобой кайталанат. Бир жолу гана керек болсо — алып салыңыз.",
    },
    {
        "words": ["специфичност", "specificity", "!important", "important", "стиль не применя", "стиль иштебей", "css иштебей",
                  "стили не работают", "перебивает", "перезаписыва"],
        "answer": "CSS иштебесе, көбүнчө *specificity* (артыкчылык) маселеси:\n"
                  "• style=\"\" > #id > .class > тег\n• Бирдей болсо — файлда *кийинки* жазылганы утат\n"
                  "• `!important` баарын жеңет, бирок аны колдонбогонуңуз оң\n"
                  "Текшерүү: F12 → элементти тандаңыз → *Styles* бөлүгүндө сызылып калган эреже — ал жеңилген.",
    },
    {
        "words": ["text-align", "line-height", "letter-spacing", "text-decoration", "подчеркиван", "text-transform",
                  "межстрочн", "выравнивание текст", "текстти тегизде", "uppercase"],
        "answer": "Текстти жасалгалоо:\n```p {\n  text-align: center;        /* left | right | justify */\n"
                  "  line-height: 1.6;          /* саптардын аралыгы */\n  letter-spacing: 1px;\n"
                  "  text-transform: uppercase; /* ЧОҢ ТАМГА */\n}\na { text-decoration: none; } /* шилтеменин астындагы сызык жок */```",
    },
    {
        "words": ["list-style", "маркер списк", "точки у списка", "тизменин чекит", "убрать точки"],
        "answer": "Тизменин чекиттерин алып салуу (менюда көп керек):\n"
                  "```ul {\n  list-style: none;\n  padding: 0;\n  margin: 0;\n}```",
    },
    {
        "words": ["float", "флоат", "обтекани", "clearfix"],
        "answer": "*float* — эски ыкма (сүрөттү текст айланып өтүшү үчүн). Макет үчүн азыр *flex* же *grid* колдонобуз.\n"
                  "```img { float: left; margin-right: 15px; }```",
    },
    {
        "words": ["calc", "min-width", "max-width", "min-height", "clamp", "максимальная ширина", "контейнер"],
        "answer": "Өлчөмдөрдү ийкемдүү кылуу:\n```.container {\n  max-width: 1200px;   /* андан кенен болбойт */\n"
                  "  margin: 0 auto;      /* ортого */\n  padding: 0 16px;\n}\n.sidebar { width: calc(100% - 300px); }\n"
                  "h1 { font-size: clamp(24px, 5vw, 48px); }  /* min, каалаган, max */```",
    },
    {
        "words": ["flex-wrap", "перенос flex", "flex-grow", "flex-shrink", "flex: 1", "flex-basis", "кийинки сапка түш"],
        "answer": "Flex'тин кошумча касиеттери:\n```.list {\n  display: flex;\n  flex-wrap: wrap;   /* сыйбаса кийинки сапка түшөт */\n"
                  "  gap: 16px;\n}\n.item {\n  flex: 1 1 250px;   /* өсөт, кичирейет, негизи 250px */\n}```",
    },
    {
        "words": ["grid-template-areas", "grid-area", "auto-fit", "auto-fill", "minmax", "grid-column", "span"],
        "answer": "Grid'тин күчтүү мүмкүнчүлүктөрү:\n```.cards {\n  display: grid;\n"
                  "  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));\n  gap: 20px;\n}\n"
                  ".big { grid-column: span 2; }   /* 2 мамычаны ээлейт */```\n"
                  "auto-fit + minmax — media query'сиз эле адаптивдүү карточкалар.",
    },
    {
        "words": ["filter: blur", "blur", "размыт", "backdrop-filter", "grayscale", "brightness", "бүдөмүк"],
        "answer": "CSS фильтрлер:\n```img { filter: grayscale(100%); }      /* ак-кара */\n"
                  "img:hover { filter: none; }\n.glass {\n  background: rgba(255,255,255,0.2);\n"
                  "  backdrop-filter: blur(10px);         /* «айнек» эффекти */\n}```",
    },
    {
        "words": ["hex", "rgb", "hsl", "цветовой код", "код цвета", "түстүн коду", "палитр"],
        "answer": "Түстөрдү жазуунун жолдору:\n```color: #ff5733;              /* HEX */\ncolor: rgb(255, 87, 51);\n"
                  "color: rgba(0, 0, 0, 0.5);    /* 0.5 — тунуктук */\ncolor: hsl(10, 100%, 60%);```\n"
                  "Түс тандоо: VS Code'до түстүн үстүнө чычканды алып барыңыз, же coolors.co сайты.",
    },
    {
        "words": ["reset css", "normalize", "сброс стилей", "отступы по умолчанию", "белая полоса", "лишний отступ"],
        "answer": "Браузердин демейки аралыктарын тазалоо — style.css'тин эң башына:\n"
                  "```* {\n  margin: 0;\n  padding: 0;\n  box-sizing: border-box;\n}\nimg { max-width: 100%; display: block; }```\n"
                  "Капталдан ак тилке чыкса — кайсы бир элемент экрандан кенен: F12 менен издеңиз.",
    },
    {
        "words": ["bem", "бэм", "название классов", "класстардын аталыш", "именование"],
        "answer": "*BEM* — класстарды түшүнүктүү атоо:\n```.card {}            /* блок */\n.card__title {}     /* элемент */\n"
                  ".card--active {}    /* модификатор */```\nКод чоңойгондо стилдер аралашпайт.",
    },
    {
        "words": ["visibility", "hidden", "видимост", "көрүнбөй", "не видно элемент", "элемент пропал"],
        "answer": "Элемент көрүнбөсө, текшериңиз:\n• `display: none` — такыр жок\n• `visibility: hidden` — орду бар, бирок көрүнбөйт\n"
                  "• `opacity: 0` — тунук\n• Башка элементтин астында калган (z-index)\n• Түсү фон менен бирдей\n"
                  "F12 → элементти тандап, Styles'ты караңыз.",
    },

    # ===== Фронтенд: JavaScript =====
    {
        "words": ["promise", "промис", "then", ".then", ".catch", "resolve", "reject", "асинхрон"],
        "answer": "*Promise* — кийин даяр боло турган натыйжа:\n"
                  "```fetch(url)\n  .then(res => res.json())\n  .then(data => console.log(data))\n"
                  "  .catch(err => console.log(\"Ката:\", err));```\nОшол эле нерсе async/await менен окууга жеңилирээк:\n"
                  "```const res = await fetch(url);\nconst data = await res.json();```",
    },
    {
        "words": ["callback", "колбэк", "коллбэк", "функцию в функцию", "функция ичинде функция"],
        "answer": "*Callback* — башка функцияга берилген функция, ал кийин чакырылат:\n"
                  "```function greet(name, done) {\n  console.log(\"Салам, \" + name);\n  done();\n}\n"
                  "greet(\"Айбек\", () => console.log(\"Бүттү\"));```\naddEventListener, setTimeout, map — баары callback кабыл алат.",
    },
    {
        "words": ["optional chaining", "nullish", "?.city", "?? \"", "cannot read properties", "cannot read property", "of undefined"],
        "answer": "«Cannot read properties of undefined» — сиз жок нерсенин ичинен маани алууга аракет кылдыңыз.\n"
                  "Текшерүү: `console.log(user)` — ал чын эле барбы?\nКорголуу жазуу:\n"
                  "```user?.address?.city      // жок болсо undefined, ката жок\nconst name = user.name ?? \"Аты жок\";```",
    },
    {
        "words": ["is not a function", "не является функцией", "map is not a function"],
        "answer": "«... is not a function» — сиз функция эмес нерсени чакырдыңыз. Көбүнчө:\n"
                  "• `data.map` — data массив эмес (объект же undefined). `console.log(data)` менен текшериңиз\n"
                  "• Функциянын атында ката\n• Функция аныкталганга чейин чакырылды",
    },
    {
        "words": ["is not defined", "не определен", "referenceerror", "аныкталган эмес"],
        "answer": "«... is not defined» — мындай өзгөрмө же функция жок:\n• Атын туура жаздыңызбы? (чоң/кичине тамга маанилүү)\n"
                  "• Өзгөрмө башка функциянын ичинде жарыяланганбы?\n• Скрипт туура туташканбы, кезеги туурабы?",
    },
    {
        "words": ["unexpected token", "syntaxerror", "синтаксис", "скобк", "кашаа"],
        "answer": "«Unexpected token / SyntaxError» — кодуңузда жазуу катасы:\n• Ачылган { ( [ жабылганбы?\n"
                  "• Тырмакча \" ' туура жабылганбы?\n• Үтүр же чекиттүү үтүр артык/жетишпейби?\n"
                  "Консолдо ката кайсы сапта экени жазылат — ошол жерди жана анын алдындагы сапты караңыз.",
    },
    {
        "words": ["this", "зис", "this деген", "что такое this", "this эмне", "контекст this", "bind", "call apply"],
        "answer": "*this* — функцияны ким чакырганын көрсөтөт:\n"
                  "```const user = {\n  name: \"Айбек\",\n  hi() { console.log(this.name); }\n};\nuser.hi();  // Айбек```\n"
                  "Жебе функцияда өзүнүн this'и жок — сырттагыны алат. Ошондуктан объекттин методдорун кадимки функция менен жазыңыз.",
    },
    {
        "words": ["object.keys", "object.values", "object.entries", "перебрать объект", "for in", "объекттин ачкыч", "объектти айлан"],
        "answer": "Объектти айлануу:\n```const user = { name: \"Айбек\", age: 18 };\nObject.keys(user);     // [\"name\", \"age\"]\n"
                  "Object.values(user);   // [\"Айбек\", 18]\nfor (const [key, value] of Object.entries(user)) {\n"
                  "  console.log(key, value);\n}```",
    },
    {
        "words": ["includes", "indexof", "find index", "findindex", "есть ли в массиве", "массивде барбы"],
        "answer": "Массивден издөө:\n```const fruits = [\"алма\", \"банан\"];\nfruits.includes(\"алма\");     // true\n"
                  "fruits.indexOf(\"банан\");     // 1 (жок болсо -1)\nusers.find(u => u.id === 5);       // объектти табат\n"
                  "users.findIndex(u => u.id === 5);  // анын индекси```",
    },
    {
        "words": ["splice", "удалить из массива", "массивден өчүр", "arr.pop", ".pop()", "unshift", ".shift()"],
        "answer": "Массивге кошуу/өчүрүү:\n```arr.push(x);      // аягына кошуу\narr.pop();        // аягынан өчүрүү\n"
                  "arr.unshift(x);   // башына кошуу\narr.shift();      // башынан өчүрүү\narr.splice(2, 1); // 2-индекстен 1 элемент өчүрүү\n"
                  "arr = arr.filter(x => x.id !== 5);  // id=5 ти өчүрүү (React'те ушундай)```",
    },
    {
        "words": ["копия массива", "копия объекта", "копировать объект", "structuredclone", "глубокая копия", "deep copy", "көчүрмө", "объектти көчүр", "массивди көчүр"],
        "answer": "Массивди/объектти көчүрүү:\n```const copy = [...arr];\nconst userCopy = { ...user, age: 20 };   // көчүрүп, бирин өзгөртүү\n"
                  "const deep = structuredClone(user);      // ичиндеги объекттер менен кошо```\n"
                  "`const b = a` — көчүрмө ЭМЕС, ошол эле объект.",
    },
    {
        "words": ["set", "new set", "уникальн", "уникалдуу", "дубликат", "повторы убрать", "new map"],
        "answer": "Кайталангандарды алып салуу:\n```const nums = [1, 2, 2, 3, 3];\nconst unique = [...new Set(nums)];  // [1, 2, 3]```\n"
                  "*Map* — ачкычы каалаган тип болгон объект:\n```const m = new Map();\nm.set(\"a\", 1);\nm.get(\"a\");  // 1```",
    },
    {
        "words": ["break", "continue", "выйти из цикла", "циклден чык", "прервать цикл"],
        "answer": "Циклди башкаруу:\n```for (let i = 1; i <= 10; i++) {\n  if (i === 3) continue;   // 3'ту өткөрүп жиберет\n"
                  "  if (i === 6) break;      // циклди токтотот\n  console.log(i);         // 1 2 4 5\n}```\n"
                  "forEach'те break иштебейт — for...of колдонуңуз.",
    },
    {
        "words": ["рекурси", "recursion", "өзүн чакыр"],
        "answer": "*Рекурсия* — функция өзүн өзү чакырат. Токтоо шарты сөзсүз керек:\n"
                  "```function factorial(n) {\n  if (n <= 1) return 1;      // токтоо шарты\n  return n * factorial(n - 1);\n}\n"
                  "factorial(5);  // 120```",
    },
    {
        "words": ["&&", "||", "логическ", "логикалык", "и или", "оператор и"],
        "answer": "Логикалык операторлор:\n```age >= 18 && hasTicket   // экөө тең true болсо\nisAdmin || isOwner       // бирөө true болсо\n"
                  "!isLoggedIn              // тескерисинче\nconst name = input || \"Конок\";   // бош болсо демейки маани```",
    },
    {
        "words": ["область видимост", "scope", "скоуп", "глобальн", "локальн переменн"],
        "answer": "*Scope* — өзгөрмө кайсы жерде көрүнөт:\n```let a = 1;              // глобалдык — баары көрөт\nfunction f() {\n"
                  "  let b = 2;            // ушул функциянын ичинде гана\n  if (true) {\n    let c = 3;          // ушул { } ичинде гана\n  }\n}```\n"
                  "let/const — блоктук, var — функциялык (ошон үчүн var'ды колдонбойбуз).",
    },
    {
        "words": ["debounce", "throttle", "дебаунс", "троттл", "поиск при вводе"],
        "answer": "*Debounce* — колдонуучу терүүнү токтоткондо гана иштетүү (издөө үчүн):\n"
                  "```let timer;\ninput.addEventListener(\"input\", () => {\n  clearTimeout(timer);\n"
                  "  timer = setTimeout(() => search(input.value), 500);\n});```",
    },
    {
        "words": ["el.style", ".style.", "изменить стиль через js", "js менен стил", "style через js"],
        "answer": "JS менен стилди өзгөртүү:\n```box.style.backgroundColor = \"red\";   // CSS'теги background-color\nbox.style.display = \"none\";```\n"
                  "Жакшыраак жолу — CSS'те класс даярдап, JS'те аны кошуу:\n```box.classList.add(\"active\");```",
    },
    {
        "words": ["remove()", "удалить элемент", "элементти өчүр", "insertadjacenthtml", "closest", "parentelement"],
        "answer": "DOM элементтери менен иштөө:\n```el.remove();                       // өчүрүү\nbtn.closest(\".card\");              // эң жакын ата-эне\n"
                  "el.parentElement;  el.children;      // ата-эне / балдар\n"
                  "list.insertAdjacentHTML(\"beforeend\", `<li>${text}</li>`);  // аягына кошуу```",
    },
    {
        "words": ["queryselectorall", "все кнопки", "бардык баскыч", "несколько элементов", "nodelist"],
        "answer": "Бир нече элементке окуя илүү:\n```document.querySelectorAll(\".btn\").forEach(btn => {\n"
                  "  btn.addEventListener(\"click\", () => {\n    btn.classList.toggle(\"active\");\n  });\n});```\n"
                  "`querySelector` — биринчисин гана табат, `querySelectorAll` — баарын.",
    },
    {
        "words": ["scroll event", "intersectionobserver", "при прокрутке", "скролл кылганда", "появление при скролле", "scrollto", "наверх кнопка"],
        "answer": "Скролл менен иштөө:\n```window.scrollTo({ top: 0, behavior: \"smooth\" });   // жогору\n\n"
                  "// Элемент экранга чыкканда класс кошуу:\nconst obs = new IntersectionObserver(entries => {\n"
                  "  entries.forEach(e => e.isIntersecting && e.target.classList.add(\"show\"));\n});\n"
                  "document.querySelectorAll(\".fade\").forEach(el => obs.observe(el));```",
    },
    {
        "words": ["window.location", "redirect", "редирект", "перейти на другую страницу", "башка бетке өт", "location.href"],
        "answer": "Башка бетке өтүү:\n```window.location.href = \"about.html\";\n// же жаңы өтмөктө:\nwindow.open(\"https://google.com\", \"_blank\");```\n"
                  "Жөн шилтеме болсо — <a href> колдонуңуз, JS керек эмес.",
    },
    {
        "words": ["clipboard", "копировать текст", "буфер обмена", "текстти көчүр"],
        "answer": "Текстти буферге көчүрүү:\n```await navigator.clipboard.writeText(\"Салам!\");\nalert(\"Көчүрүлдү\");```\n"
                  "Иштеши үчүн сайт https же localhost'то болушу керек.",
    },
    {
        "words": ["canvas", "канвас", "рисовать на странице", "сүрөт тарт"],
        "answer": "*Canvas* — JS менен сүрөт тартуу:\n```<canvas id=\"c\" width=\"300\" height=\"200\"></canvas>```\n"
                  "```const ctx = document.getElementById(\"c\").getContext(\"2d\");\nctx.fillStyle = \"tomato\";\n"
                  "ctx.fillRect(20, 20, 100, 50);```",
    },
    {
        "words": ["валидация формы js", "проверка формы", "форманы текшер", "проверить email", "regex email"],
        "answer": "Форманы JS менен текшерүү:\n```form.addEventListener(\"submit\", e => {\n  e.preventDefault();\n"
                  "  const email = form.email.value.trim();\n  if (!email.includes(\"@\")) {\n"
                  "    error.textContent = \"Email туура эмес\";\n    return;\n  }\n  // жөнөтүү...\n});```",
    },
    {
        "words": ["todo", "тудушк", "туду", "todo list", "список дел", "иштердин тизмеси"],
        "answer": "ToDo тизмеси — 3 кадам:\n1) Массив: `let todos = [];`\n2) Кошуу: input'тун маанисин `todos.push({ id: Date.now(), text, done: false })`\n"
                  "3) `render()` функциясы: тизмени тазалап, массивден кайра чыгарат\n"
                  "Сактоо үчүн — localStorage + JSON. Кайсы кадамда токтоп калдыңыз — кодуңузду жибериңиз.",
    },

    # ===== Фронтенд: React =====
    {
        "words": ["onclick", "onclick react", "react onclick", "onclick в react", "react'те click", "обработчик в react", "react'те баскыч", "событие в react", "onsubmit"],
        "answer": "React'те окуялар:\n```<button onClick={() => setCount(count + 1)}>+1</button>\n\n"
                  "<form onSubmit={e => { e.preventDefault(); save(); }}>```\n"
                  "Ката: `onClick={handle()}` — дароо чакырылат. Туурасы: `onClick={handle}` же `onClick={() => handle(id)}`.",
    },
    {
        "words": ["fragment", "фрагмент", "<>", "одного родителя", "adjacent jsx"],
        "answer": "JSX бир гана ата-эне элементти кайтарышы керек. Ашыкча div кошпош үчүн — *фрагмент*:\n"
                  "```return (\n  <>\n    <h1>Аталыш</h1>\n    <p>Текст</p>\n  </>\n);```",
    },
    {
        "words": ["classname", "стили в react", "css в react", "react'те стил", "css module", "module.css", "inline style react"],
        "answer": "React'те стилдер:\n```import \"./App.css\";\n<div className=\"card\">...</div>     // class эмес, className\n\n"
                  "import s from \"./Card.module.css\";\n<div className={s.card}>...</div>   // CSS модулдар\n\n"
                  "<div style={{ color: \"red\", fontSize: 20 }}>...</div>```",
    },
    {
        "words": ["children", "чилдрен", "props.children"],
        "answer": "*children* — компоненттин ичине жазылган нерсе:\n```function Card({ children }) {\n"
                  "  return <div className=\"card\">{children}</div>;\n}\n\n<Card>\n  <h2>Салам</h2>\n</Card>```",
    },
    {
        "words": ["lifting state", "поднять состояние", "передать данные родителю", "из дочернего в родител", "ата-энеге маалымат"],
        "answer": "Балдан ата-энеге маалымат берүү — ата-эне функцияны props менен берет:\n"
                  "```function Parent() {\n  const [name, setName] = useState(\"\");\n  return <Child onChange={setName} />;\n}\n"
                  "function Child({ onChange }) {\n  return <input onChange={e => onChange(e.target.value)} />;\n}```",
    },
    {
        "words": ["custom hook", "кастомный хук", "свой хук", "өз хугу"],
        "answer": "Өзүңүздүн хук — `use` менен башталган функция, ичинде башка хуктар:\n"
                  "```function useFetch(url) {\n  const [data, setData] = useState(null);\n  useEffect(() => {\n"
                  "    fetch(url).then(r => r.json()).then(setData);\n  }, [url]);\n  return data;\n}\n\nconst users = useFetch(\"/api/users\");```",
    },
    {
        "words": ["usereducer", "редюсер", "reducer", "dispatch"],
        "answer": "*useReducer* — татаал state үчүн:\n```function reducer(state, action) {\n  switch (action.type) {\n"
                  "    case \"add\": return [...state, action.item];\n    case \"remove\": return state.filter(i => i.id !== action.id);\n"
                  "    default: return state;\n  }\n}\nconst [items, dispatch] = useReducer(reducer, []);\n"
                  "dispatch({ type: \"add\", item });```",
    },
    {
        "words": ["бесконечный рендер", "too many re-renders", "infinite loop", "бесконечный цикл", "maximum update depth",
                  "токтобой жаңыр", "много запросов"],
        "answer": "Токтобой кайра рендер болсо:\n• `onClick={setCount(1)}` → `onClick={() => setCount(1)}`\n"
                  "• useEffect'те көз карандылык массиви жок → `useEffect(() => {...}, [])`\n"
                  "• useEffect ичинде өзүнүн көз карандылыгын өзгөртүп жатасыз\nКодуңузду жиберсеңиз, так айтып берем.",
    },
    {
        "words": ["state не обновля", "стейт не меняется", "state өзгөрбө", "массив в state", "объект в state", "мутац", "push в state"],
        "answer": "React'те state'ти түз өзгөртүүгө болбойт — жаңы көчүрмө бериңиз:\n"
                  "```setItems([...items, newItem]);                     // кошуу\nsetItems(items.filter(i => i.id !== id));         // өчүрүү\n"
                  "setUser({ ...user, name: \"Нурай\" });              // объект```\n"
                  "`items.push(x); setItems(items)` — иштебейт. setState'тен кийин console.log эски маанини көрсөтөт — бул нормалдуу.",
    },
    {
        "words": ["each child in a list", "unique key prop", "warning key"],
        "answer": "«Each child in a list should have a unique key» — map'теги ар бир элементке уникалдуу key бериңиз:\n"
                  "```{users.map(u => <li key={u.id}>{u.name}</li>)}```\nИндексти (`key={i}`) тизме өзгөрбөсө гана колдонуңуз.",
    },
    {
        "words": ["загрузка данных react", "loading", "лоадер", "спиннер", "жүктөлүп жатат"],
        "answer": "Маалымат жүктөлүп жатканда:\n```const [loading, setLoading] = useState(true);\nconst [error, setError] = useState(null);\n\n"
                  "useEffect(() => {\n  fetch(url)\n    .then(r => r.json())\n    .then(setData)\n    .catch(setError)\n"
                  "    .finally(() => setLoading(false));\n}, []);\n\nif (loading) return <p>Жүктөлүүдө...</p>;\nif (error) return <p>Ката</p>;```",
    },
    {
        "words": ["react.lazy", "lazy(", "suspense", "code splitting", "ленивая загрузка компонент"],
        "answer": "Компонентти кийин жүктөө (сайт тезирээк ачылат):\n```const About = React.lazy(() => import(\"./About\"));\n\n"
                  "<Suspense fallback={<p>Жүктөлүүдө...</p>}>\n  <About />\n</Suspense>```",
    },
    {
        "words": ["next.js", "nextjs", "некст", "next js", "ssr", "серверный рендер"],
        "answer": "*Next.js* — React'тин үстүндөгү фреймворк: файл боюнча роутинг, сервердик рендер, SEO жакшы.\n"
                  "Баштоо: `npx create-next-app@latest`. Адегенде React'ти жакшы үйрөнүп алыңыз — Next.js андан кийин жеңил болот.",
    },
    {
        "words": ["react query", "tanstack", "swr", "zustand", "зустанд", "менеджер состояния", "state manager"],
        "answer": "React'те маалымат башкаруу китепканалары:\n• *TanStack Query* — серверден маалымат алуу, кэш, жүктөө абалы\n"
                  "• *Zustand* — жөнөкөй глобалдык state (Redux'тан жеңил)\n• *Redux Toolkit* — чоң долбоорлор үчүн\n"
                  "Адегенде useState + useContext менен жасап көрүңүз.",
    },
    {
        "words": ["strictmode", "strict mode", "два раза", "эки жолу иштейт", "дважды вызывается", "console.log два раза"],
        "answer": "Dev режиминде useEffect же console.log эки жолу иштесе — бул *StrictMode*, ката эмес. "
                  "React атайын эки жолу текшерет. Production'до бир жолу иштейт. main.jsx'тен <StrictMode>'ду алсаңыз да болот.",
    },

    # ===== Фронтенд: инструменты и практика =====
    {
        "words": ["package.json", "package.json эмне", "что такое package.json", "пакет", "зависимост", "dependencies", "npm i ", "npm install пакет", "китепкана орнот"],
        "answer": "*package.json* — долбоордун паспорту: аты, скрипттер жана китепканалар.\n"
                  "```npm install axios        # китепкана кошуу\nnpm uninstall axios      # өчүрүү\nnpm install              # баарын орнотуу (node_modules)```\n"
                  "node_modules'ту GitHub'ка жүктөбөңүз — .gitignore'го кошуңуз.",
    },
    {
        "words": ["figma", "фигма", "макет", "верстка по макету", "макеттен", "дизайн из фигмы", "pixel perfect"],
        "answer": "Figma макетинен сайт жасоо:\n1) Адегенде бөлүктөргө бөлүңүз: header, hero, карточкалар, footer\n"
                  "2) Элементти тандаңыз → оң жакта *Inspect / Dev Mode* — өлчөмдөр, түстөр, шрифт\n"
                  "3) Сүрөттөрдү: элемент → *Export* (PNG/SVG)\n4) Адегенде HTML структурасы, анан CSS\n"
                  "Desktop'ту бүтүргөндөн кийин адаптивге өтүңүз.",
    },
    {
        "words": ["svg", "свг", "вектор"],
        "answer": "*SVG* — сапаты бузулбаган вектордук сүрөт (иконкалар, логотип):\n"
                  "```<img src=\"logo.svg\" alt=\"Logo\">```\nЖе кодун түз HTML'ге коюңуз — анда CSS менен түсүн өзгөртсө болот: `svg path { fill: red; }`",
    },
    {
        "words": ["оптимизац", "скорость сайта", "сайт медленн", "сайт жай", "lighthouse", "webp", "сжать картинк", "loading=\"lazy\"", "loading lazy", "lazy load"],
        "answer": "Сайтты тездетүү:\n• Сүрөттөрдү кысыңыз (squoosh.app), *WebP* форматына өткөрүңүз\n"
                  "• `<img loading=\"lazy\">` — экранга чыкканда гана жүктөлөт\n• Колдонулбаган CSS/JS'ти алып салыңыз\n"
                  "Текшерүү: F12 → *Lighthouse* → Analyze.",
    },
    {
        "words": ["кроссбраузер", "в safari", "в другом браузере", "башка браузерде", "can i use", "caniuse", "префикс"],
        "answer": "Башка браузерде башкача көрүнсө:\n• caniuse.com'дон касиет колдоого алынганын текшериңиз\n"
                  "• CSS reset колдонуңуз\n• Safari үчүн кээде `-webkit-` префикси керек\n"
                  "Телефонду текшерүү: F12 → телефон иконкасы (Device Toolbar).",
    },
    {
        "words": ["отладк", "debug", "дебаг", "breakpoint", "debugger", "катаны кантип тап", "как найти ошибку"],
        "answer": "Катаны табуу кадамдары:\n1) F12 → *Console* — кызыл катаны окуңуз, сап номерин басыңыз\n"
                  "2) Шектүү жерге `console.log(өзгөрмө)` коюңуз\n3) Же коддо `debugger;` жазыңыз — браузер ошол жерде токтойт\n"
                  "4) *Network* өтмөгү — fetch суроолору кетип жатабы\nТаба албасаңыз — ката текстин жана кодду жибериңиз.",
    },
    {
        "words": ["stash", "стэш", "сохранить изменения временно", "pull request", "пулл реквест", "fork", "форк"],
        "answer": "Git'те:\n```git stash        # өзгөрүүлөрдү убактылуу жашыруу\ngit stash pop    # кайра кайтаруу```\n"
                  "*Fork* — башкалардын репосун өзүңүзгө көчүрүү. *Pull Request* — өзгөрүүңүздү башка бутакка/репого "
                  "кошууну сунуштоо: GitHub → *Compare & pull request*.",
    },
    {
        "words": ["коммит сообщение", "commit message", "как назвать коммит", "коммиттин аты"],
        "answer": "Жакшы коммит аты — эмне өзгөргөнүн кыска айтат:\n```git commit -m \"Add header and navigation\"\n"
                  "git commit -m \"Fix mobile menu\"```\n«update», «asdf» деп жазбаңыз. Ар бир бүткөн кичине иш — өзүнчө коммит.",
    },
    {
        "words": ["jquery", "джейквери", "жквери"],
        "answer": "*jQuery* — эски китепкана. Азыр анын ордуна кадимки JS колдонобуз:\n"
                  "```$(\".btn\")           →  document.querySelector(\".btn\")\n$(el).on(\"click\")   →  el.addEventListener(\"click\")\n"
                  "$.ajax()           →  fetch()```",
    },
    {
        "words": ["webpack", "вебпак", "сборщик", "bundler", "build", "npm run build", "dist папка"],
        "answer": "*Build* — долбоорду интернетке чыгаруу үчүн даярдоо:\n```npm run build```\n"
                  "Натыйжа *dist* (Vite) же *build* (CRA) папкасына түшөт — ошону хостингге жүктөйсүз. "
                  "Vercel/Netlify муну өзү жасайт.",
    },

    # ===== Карьера =====
    {
        "words": ["портфолио", "portfolio", "резюме", "resume", "cv", "вакансия", "вакансии", "жумуш тап", "работу найти",
                  "собеседован", "интервью", "junior", "джуниор", "стажировк"],
        "answer": "Жумушка даярдык:\n• *GitHub* — 20+ репозиторий, ар биринде README жана сайттын шилтемеси\n"
                  "• *Портфолио сайт* — React'те, Vercel'де, 5–10 мыкты долбоор\n"
                  "• *Резюме* — 1 бет: стек, долбоорлор шилтемелери менен, байланыш\n"
                  "• Собеседование үчүн: JS негиздери (замыкание, this, промистер), React хуктары, Git\n"
                  "Кайсы бөлүгүнө жардам керек — жазыңыз.",
    },
    {
        "words": ["программист", "программирование", "айти", "it'ге", "it кантип", "веб-разработ", "веб разработ"],
        "low": True,
        "answer": "Веб-иштеп чыгуу жолу: HTML → CSS (Flex, Grid, адаптив) → JavaScript (DOM, fetch) → Git → React → "
                  "долбоорлор жана портфолио. Ар бир темада кичинекей долбоор жасаңыз — эң жакшы үйрөнүү ушул 💪",
    },
]
