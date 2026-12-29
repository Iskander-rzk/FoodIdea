import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import QtQuick.Layouts
import QtQuick.Dialogs as QuickDialogs

ApplicationWindow {
    id: window
    visible: true
    width: 390
    height: 844
    minimumWidth: 320
    minimumHeight: 560
    title: "Food Idea"

    Material.theme: Material.Light
    Material.accent: "#4F805B"
    Material.primary: "#4F805B"
    Material.foreground: "#20352A"

    background: Rectangle { color: "#F5F6F0" }

    AuthPage {
        anchors.fill: parent
        visible: apiClient.state === "signedOut"
    }

    BusyIndicator {
        anchors.centerIn: parent
        running: apiClient.state === "loading"
        visible: running
    }

    Loader {
        id: profile
        objectName: "profileLoader"
        anchors.fill: parent
        active: ["guest", "online", "offline"].includes(apiClient.state)
        source: "ProfileContent.qml"
        focus: active
    }
}
