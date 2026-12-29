import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: page
    color: "#F5F6F0"
    property bool signup: false
    function submitForm() {
        if (apiClient.busy) return
        warning.text = ""
        page.forceActiveFocus()
        apiClient.authenticate(signup, nickname.text, mail.text, password.text)
    }
    Connections {
        target: apiClient
        function onFailed(message, registered) {
            if (registered) page.signup = false
            warning.text = message
        }
        function onProfileChanged() {
            password.clear()
            nickname.clear()
            mail.clear()
            warning.text = ""
            page.signup = false
            page.forceActiveFocus()
        }
    }
    component Field : TextField {
        Layout.fillWidth: true
        implicitHeight: 52
        leftPadding: 16
        font.pixelSize: 15
        color: "#20352A"
        placeholderTextColor: "#69776D"
        background: Rectangle {
            radius: 15
            color: "white"
            border.color: parent.activeFocus ? "#377652" : "#DBE4DA"
        }
    }
    Flickable {
        anchors.fill: parent
        clip: true
        contentHeight: Math.max(height, form.implicitHeight + 60)
        boundsBehavior: Flickable.StopAtBounds
        ColumnLayout {
            id: form
            width: Math.min(390, page.width - 44)
            x: (page.width - width)/2
            y: Math.max(28, (page.height - implicitHeight)/2)
            spacing: 12
            Image {
                source: "rabbit.png"
                Layout.preferredWidth: 80
                Layout.preferredHeight: 80
                Layout.alignment: Qt.AlignHCenter
            }
            Label {
                text: "Food Idea"
                color: "#427656"
                font.bold: true
                font.pixelSize: 18
                Layout.alignment: Qt.AlignHCenter
            }
            Label {
                Layout.topMargin: 14
                text: page.signup ? "Новый аккаунт" : "Вход в аккаунт"
                font.pixelSize: 26
                font.bold: true
                color: "#20352A"
            }
            Field {
                id: nickname
                visible: page.signup
                placeholderText: "Никнейм"
                maximumLength: 50
                onAccepted: mail.forceActiveFocus()
            }
            Field {
                id: mail
                placeholderText: "Электронная почта"
                maximumLength: 100
                inputMethodHints: Qt.ImhEmailCharactersOnly | Qt.ImhNoAutoUppercase
                onAccepted: password.forceActiveFocus()
            }
            Field {
                id: password
                echoMode: TextInput.Password
                placeholderText: "Пароль от 8 символов"
                onAccepted: page.submitForm()
            }
            Label {
                id: warning
                Layout.fillWidth: true
                visible: text.length > 0
                color: "#A53333"
                wrapMode: Text.Wrap
                textFormat: Text.PlainText
            }
            Button {
                Layout.fillWidth: true
                implicitHeight: 52
                enabled: !apiClient.busy
                text: apiClient.busy ? "Подождите…" : page.signup ? "Зарегистрироваться" : "Войти"
                background: Rectangle {
                    radius: 16
                    color: parent.down ? "#255339" : "#387350"
                }
                contentItem: Text {
                    text: parent.text
                    color: "white"
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    font.pixelSize: 16
                    font.bold: true
                }
                onClicked: page.submitForm()
            }
            Button {
                Layout.fillWidth: true
                implicitHeight: 46
                enabled: !apiClient.busy

                text: page.signup
                    ? "Уже есть аккаунт? Войти"
                    : "Нет аккаунта? Зарегистрироваться"

                background: Rectangle {
                    radius: 16
                    color: parent.down ? "#D5E6D8"
                        : parent.hovered ? "#E5EFE2"
                        : "transparent"
                }

                contentItem: Text {
                    text: parent.text
                    color: parent.enabled ? "#387350" : "#94A89A"
                    font.pixelSize: 14
                    font.weight: Font.Medium
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }

                onClicked: {
                    page.signup = !page.signup
                    password.clear()
                    warning.text = ""
                }
            }
            Button {
                Layout.fillWidth: true
                enabled: !apiClient.busy
                implicitHeight: 48
                background: Rectangle { radius: 16; color: parent.down ? "#CEDFCE" : "#E4EEE3" }
                contentItem: Text {
                    text: "Продолжить без аккаунта"
                    color: "#2C583A"
                    font.pixelSize: 15
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                onClicked: apiClient.guest()
            }
            Label {
                Layout.fillWidth: true
                text: "Данные гостя остаются на устройстве и доступны всем, кто выберет этот режим."
                wrapMode: Text.Wrap
                color: "#55685B"
                font.pixelSize: 12
            }
        }
    }
}
