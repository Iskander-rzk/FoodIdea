import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: root
    required property var api
    required property var controller
    implicitHeight: panel.implicitHeight + 32
    radius: 20
    color: "white"
    border.color: "#E7EBE2"
    property var record: null
    property bool ready: false
    property bool editing: false
    property bool sending: false
    property bool retry: false
    property bool problem: false
    property string note: ""
    property string verb: ""
    property var payload: ({})
    readonly property bool online: api.state === "online"
    readonly property var sexes: ["male", "female"]
    readonly property var levels: ["sedentary", "light", "moderate", "high", "very_high"]
    readonly property var goals: ["weight_loss", "maintenance", "weight_gain"]
    readonly property var keys: ["custom_calories","custom_protein","custom_fat","custom_carbs"]
    readonly property var units: ["Калории, ккал","Белки, г","Жиры, г","Углеводы, г"]
    readonly property var caps: [10000, 1000, 1000, 1500]
    readonly property var defaults: [2000, 100, 70, 250]
    function message(t, bad) { note = t; problem = !!bad }
    function syncGoals(p) {
        const a = keys.map((k,i) => p[k] == null ? defaults[i] : Number(p[k]))
        if (a[0] < 500 || a.some((n,i) => !isFinite(n) || n < 0 || n > caps[i])) {
            message("Профиль сохранён на сервере. Цели выходят за пределы локального меню.", true)
            return
        }
        const g = controller.nutritionGoals
        if ([g.calories,g.protein,g.fat,g.carbs].some((v,i) => Number(v) !== a[i]))
            controller.setNutritionGoals(a[0],a[1],a[2],a[3])
    }
    function dispatch(method, body) {
        if (sending || !online || api.busy) return
        sending = true
        verb = method
        payload = body
        message("")
        api.requestNutrition(method, body)
    }
    function resume() {
        if (api.busy) return
        if (retry) {
            retry = false
            if (online) api.requestNutrition(verb, payload)
            else { sending = false; message("Не удалось обновить сеанс.", true) }
        } else if (online && !ready && !sending && !problem) dispatch("GET", {})
    }
    Component.onCompleted: Qt.callLater(resume)
    Connections {
        target: root.api
        function onBusyChanged() { root.resume() }
        function onProfileChanged() {
            if (root.online && !root.ready) root.problem = false
            Qt.callLater(root.resume)
        }
        function onNutritionResult(method, status, data) {
            if (!root.sending || method !== root.verb) return
            if (status === 401 && !root.retried) {
                root.retried = true
                root.retry = true
                if (!root.api.busy) root.api.renew()
                return
            }
            root.retried = false
            root.sending = false
            if ((status === 404 && method === "GET" && data.detail !== "Not Found")
                    || (method === "DELETE" && status === 204)) {
                root.ready = true
                root.record = null
                root.editing = false
                root.message(method === "DELETE" ? "Профиль удалён. Аккаунт сохранён." : "")
                if (method === "DELETE") root.syncGoals({})
                return
            }
            if ((status === 200 || status === 201) && data.user_id) {
                root.record = data
                root.ready = true
                root.editing = false
                root.message(method === "GET" ? "" : "Профиль сохранён")
                root.syncGoals(data)
                return
            }
            let t = "Нет ответа сервера. Проверьте подключение."
            if (status === 422) {
                const d = data.detail
                t = typeof d === "string" ? d : (d && d.length ? d[0].msg : "Проверьте поля профиля.")
            } else if (status === 409 || status === 404) {
                t = method === "GET" ? "Проверьте подключение маршрута профиля на сервере."
                                     : "Профиль изменился. Обновите данные с сервера."
            } else if (status > 0) t = "Ошибка сервера (" + status + "). Повторите запрос."
            root.message(t, true)
        }
    }
    property bool retried: false
    function begin() {
        const p = record || {}
        sex.currentIndex = sexes.indexOf(p.sex)
        birthday.text = p.birth_date ? p.birth_date.split("-").reverse().join(".") : ""
        stature.text = String(p.height ?? "")
        mass.text = String(p.weight ?? "")
        activity.currentIndex = levels.indexOf(p.activity_level)
        aim.currentIndex = goals.indexOf(p.goal)
        targetMass.text = String(p.target_weight ?? "")
        speed.text = String(p.weekly_weight_change ?? "")
        manual.checked = keys.some(k => p[k] != null)
        for (let i=0; i<4; ++i) macros.itemAt(i).text = String(p[keys[i]] ?? "")
        message("")
        editing = true
    }
    function numeric(field, limit) {
        const s = field.text.trim().replace(",",".")
        if (!/^[0-9]+([.][0-9]{1,2})?$/.test(s) || Number(s) <= 0 || Number(s) > limit)
            throw new Error("Проверьте поле «" + field.title + "»")
        return Number(s)
    }
    function save() {
        try {
            if (sex.currentIndex < 0 || activity.currentIndex < 0 || aim.currentIndex < 0)
                throw new Error("Выберите пол, активность и цель.")
            const d = Date.fromLocaleString(Qt.locale("ru_RU"), birthday.text.trim(), "dd.MM.yyyy")
            if (!isFinite(d.getTime()) || Qt.formatDate(d,"dd.MM.yyyy") !== birthday.text.trim()
                    || Qt.formatDate(d,"yyyy-MM-dd") >= Qt.formatDate(new Date(),"yyyy-MM-dd"))
                throw new Error("Введите прошедшую дату в формате ДД.ММ.ГГГГ.")
            const p = {
                sex: sexes[sex.currentIndex], birth_date: Qt.formatDate(d,"yyyy-MM-dd"),
                height: numeric(stature,999.99), weight: numeric(mass,999.99),
                activity_level: levels[activity.currentIndex], goal: goals[aim.currentIndex],
                target_weight: null, weekly_weight_change: null
            }
            if (aim.currentIndex !== 1) {
                p.target_weight = numeric(targetMass,999.99)
                p.weekly_weight_change = numeric(speed,99.99)
                if (aim.currentIndex === 0 && p.target_weight >= p.weight)
                    throw new Error("Для снижения веса укажите цель ниже текущего веса.")
                if (aim.currentIndex === 2 && p.target_weight <= p.weight)
                    throw new Error("Для набора веса укажите цель выше текущего веса.")
            }
            for (let i=0; i<4; ++i) {
                const s = manual.checked ? macros.itemAt(i).text.trim() : ""
                const min = i === 0 ? 500 : 0
                if (s && (!/^[0-9]+$/.test(s) || Number(s) < min || Number(s) > caps[i]))
                    throw new Error(units[i] + " — целое число от " + min + " до " + caps[i])
                p[keys[i]] = s ? Number(s) : null
            }
            if (record) {
                const changes = {}
                for (const k in p) {
                    const v = record[k]
                    if (typeof p[k] === "number" && v != null && Number(v) === p[k]) continue
                    if (v !== p[k]) changes[k] = p[k]
                }
                if (!Object.keys(changes).length) { editing = false; message(""); return }
                dispatch("PATCH", changes)
            } else dispatch("POST", p)
        } catch(e) { message(e.message, true) }
    }
    component Caption: Label {
        Layout.fillWidth: true
        wrapMode: Text.Wrap
        textFormat: Text.PlainText
        color: "#627367"
        font.pixelSize: 13
    }
    component Field: ColumnLayout {
        property alias text: input.text
        property alias title: legend.text
        property alias hint: input.placeholderText
        property alias mask: input.inputMask
        property alias hints: input.inputMethodHints
        Layout.fillWidth: true
        Layout.preferredWidth: 120
        spacing: 0
        Caption { id: legend }
        TextField {
            id: input
            Layout.fillWidth: true
            Layout.minimumWidth: 0
            Layout.preferredWidth: 100
            inputMethodHints: Qt.ImhFormattedNumbersOnly
            selectByMouse: true
        }
    }
    component Choice: ComboBox {
        Layout.fillWidth: true
        Layout.preferredWidth: 150
        currentIndex: -1
        displayText: currentIndex < 0 ? "Выберите" : currentText
    }
    ColumnLayout {
        id: panel
        x: 16
        y: 16
        width: parent.width - 32
        spacing: 8
        Label { text: "Профиль и цели"; font.bold: true; font.pixelSize: 19; color: "#20352A" }
        Caption {
            visible: !root.online || root.sending
            text: !root.online ? "Для работы с профилем нужно подключение к серверу."
                  : root.verb === "GET" ? "Загрузка…" : "Сохранение…"
        }
        Caption {
            visible: root.ready && !root.editing
            text: root.record ? ["Снижение веса","Поддержание веса","Набор веса"][root.goals.indexOf(root.record.goal)]
                + "  ·  " + Number(root.record.weight) + " кг"
                + (root.record.target_weight != null ? " → " + Number(root.record.target_weight) + " кг" : "")
                : "Добавьте параметры и выберите цель питания."
        }
        Caption {
            visible: !!root.record && !root.editing
            text: root.record ? Number(root.record.height) + " см  ·  " + ["Минимальная","Низкая","Средняя","Высокая","Очень высокая"][root.levels.indexOf(root.record.activity_level)] + " активность" : ""
        }
        ColumnLayout {
            visible: root.editing
            enabled: root.online && !root.sending
            Layout.fillWidth: true
            spacing: 6
            Caption { text: "Пол" }
            Choice { id: sex; model: ["Мужской","Женский"] }
            Field {
                id: birthday
                title: "Дата рождения"
                hint: "ДД.ММ.ГГГГ"
                mask: "99.99.9999;_"; hints: Qt.ImhDigitsOnly
            }
            Button {
                text: "Выбрать в календаре"
                flat: true
                onClicked: {
                    const d = Date.fromLocaleString(Qt.locale("ru_RU"), birthday.text, "dd.MM.yyyy")
                    birthYear.value = isFinite(d.getTime()) ? d.getFullYear() : new Date().getFullYear() - 25
                    birthMonth.currentIndex = isFinite(d.getTime()) ? d.getMonth() : 0
                    calendar.open()
                }
            }
            RowLayout {
                Layout.fillWidth: true
                Field { id: stature; title: "Рост, см"; hint: "180" }
                Field { id: mass; title: "Вес, кг"; hint: "75" }
            }
            Caption { text: "Физическая активность" }
            Choice { id: activity; model: ["Минимальная","Низкая","Средняя","Высокая","Очень высокая"] }
            Caption { text: "Цель питания" }
            Choice { id: aim; model: ["Снижение веса","Поддержание веса","Набор веса"] }
            RowLayout {
                Layout.fillWidth: true
                visible: aim.currentIndex === 0 || aim.currentIndex === 2
                Field { id: targetMass; title: "Цель, кг"; hint: "70" }
                Field { id: speed; title: "Кг в неделю"; hint: "0,5" }
            }
            Switch { id: manual; text: "Задать КБЖУ вручную"; Layout.fillWidth: true }
            GridLayout {
                Layout.fillWidth: true
                columns: 2
                visible: manual.checked
                Repeater {
                    id: macros
                    model: 4
                    Field {
                        required property int index
                        title: root.units[index]
                        hint: String(root.defaults[index])
                        hints: Qt.ImhDigitsOnly
                    }
                }
            }
            Caption {
                text: "Авторасчёт пока недоступен. Для пустых полей меню использует стандартные цели приложения."
            }
        }
        Caption {
            visible: text.length > 0
            text: root.note
            color: root.problem ? "#A33232" : "#316641"
        }
        Button {
            Layout.fillWidth: true
            visible: root.online && root.ready
            enabled: !root.sending && !root.api.busy
            highlighted: true
            text: root.editing ? "Сохранить" : root.record ? "Изменить профиль" : "Создать профиль"
            onClicked: root.editing ? root.save() : root.begin()
        }
        Button {
            Layout.fillWidth: true
            visible: root.editing
            enabled: !root.sending
            flat: true
            text: "Отмена"
            onClicked: { root.editing = false; root.message("") }
        }
        Button {
            Layout.fillWidth: true
            visible: root.online && root.problem
            enabled: !root.sending && !root.api.busy
            text: "Загрузить с сервера"
            onClicked: root.dispatch("GET", {})
        }
        Button {
            Layout.fillWidth: true
            visible: root.online && !!root.record && root.editing
            enabled: !root.sending && !root.api.busy
            flat: true
            text: "Удалить профиль"
            onClicked: confirmation.open()
        }
    }
    Dialog {
        id: calendar
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: Math.min(380, parent.width - 16)
        height: Math.min(450, parent.height - 16)
        padding: 10
        modal: true
        title: "Дата рождения"
        contentItem: ColumnLayout {
            ComboBox {
                id: birthMonth
                Layout.fillWidth: true
                model: ["Январь","Февраль","Март","Апрель","Май","Июнь",
                        "Июль","Август","Сентябрь","Октябрь","Ноябрь","Декабрь"]
            }
            SpinBox {
                id: birthYear
                Layout.fillWidth: true
                from: 1
                to: new Date().getFullYear()
                value: new Date().getFullYear() - 25
                editable: true
                textFromValue: (n, loc) => String(n)
            }
            DayOfWeekRow { Layout.fillWidth: true; locale: Qt.locale("ru_RU") }
            MonthGrid {
                Layout.fillWidth: true
                Layout.fillHeight: true
                month: Math.max(0, birthMonth.currentIndex)
                year: birthYear.value
                locale: Qt.locale("ru_RU")
                onClicked: function(date) {
                    birthday.text = Qt.formatDate(date, "dd.MM.yyyy")
                    calendar.close()
                }
            }
            Button { text: "Отмена"; flat: true; onClicked: calendar.close() }
        }
    }
    Dialog {
        id: confirmation
        height: 224
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: Math.min(330, parent.width - 32)
        modal: true
        title: "Удалить профиль?"
        contentItem: Label { text: "Параметры и цели будут удалены. Аккаунт сохранится."; wrapMode: Text.Wrap }
        footer: DialogButtonBox {
            Button { text: "Отмена"; DialogButtonBox.buttonRole: DialogButtonBox.RejectRole }
            Button { text: "Удалить"; DialogButtonBox.buttonRole: DialogButtonBox.AcceptRole }
        }
        onAccepted: root.dispatch("DELETE", {})
    }
}
