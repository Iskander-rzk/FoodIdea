import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: panel
    radius: 20
    color: "white"
    border.color: "#E7EBE2"
    implicitHeight: form.implicitHeight + 24
    ColumnLayout {
        id: form
        x: 14
        y: 12
        width: parent.width - 28
        spacing: 6
        Button {
            id: toggle
            Layout.fillWidth: true
            checkable: true
            text: checked ? "Свернуть регистрацию" : "Создать аккаунт"
            enabled: !apiClient.busy
            onCheckedChanged: {
                password.clear()
                feedback.text = ""
            }
        }
        ColumnLayout {
            visible: toggle.checked
            Layout.fillWidth: true
            enabled: !apiClient.busy
            TextField {
                id: nickname
                Layout.fillWidth: true
                placeholderText: "Никнейм от 3 символов"
                maximumLength: 50
            }
            TextField {
                id: email
                Layout.fillWidth: true
                placeholderText: "Электронная почта"
                inputMethodHints: Qt.ImhEmailCharactersOnly | Qt.ImhNoAutoUppercase
                maximumLength: 100
            }
            TextField {
                id: password
                Layout.fillWidth: true
                placeholderText: "Пароль от 8 символов"
                echoMode: TextInput.Password
                onAccepted: submit.clicked()
            }
            Button {
                id: submit
                Layout.fillWidth: true
                highlighted: true
                text: "Зарегистрироваться"
                onClicked: {
                    feedback.text = ""
                    apiClient.registerUser(nickname.text, email.text, password.text)
                }
            }
            Button {
                Layout.fillWidth: true
                flat: true
                text: "Проверить соединение"
                onClicked: {
                    feedback.text = ""
                    apiClient.checkHealth()
                }
            }
        }
        BusyIndicator {
            Layout.alignment: Qt.AlignHCenter
            running: apiClient.busy
            visible: running
        }
        Label {
            id: feedback
            Layout.fillWidth: true
            visible: text.length > 0
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
        }
    }
    Connections {
        target: apiClient
        function onResult(success, registration, message) {
            if (registration && success) {
                nickname.clear()
                email.clear()
                password.clear()
                toggle.checked = false
            }
            feedback.color = success ? "#336941" : "#A32D27"
            feedback.text = message
        }
    }
}
