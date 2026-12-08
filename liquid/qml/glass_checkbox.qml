import QtQuick 2.15

Rectangle {
    id: root
    color: "transparent"
    radius: 11

    property bool checked: false
    property string text: ""
    property color accentColor: "#3b82f6"
    property color trackOffColor: "#3a3a3a"
    property color textColor: "#ffffff"
    property color focusColor: "#3b82f6"
    property bool reduceMotion: false

    signal toggled(bool checked)

    implicitWidth: track.width + (labelText.text !== "" ? 10 + labelText.implicitWidth : 0) + 2
    implicitHeight: 32

    Row {
        id: row
        spacing: 10
        anchors.verticalCenter: parent.verticalCenter
        anchors.left: parent.left
        anchors.leftMargin: 1

        Rectangle {
            id: track
            objectName: "track"
            width: 38
            height: 22
            radius: 11
            color: root.checked ? root.accentColor : root.trackOffColor
            border.color: Qt.rgba(1, 1, 1, 0.25)
            border.width: 1

            Rectangle {
                id: knob
                width: 16
                height: 16
                radius: 8
                color: "#fafafa"
                y: 3
                x: root.checked ? 19 : 3

                Behavior on x {
                    NumberAnimation {
                        duration: root.reduceMotion ? 0 : 180
                        easing.type: Easing.OutCubic
                    }
                }
            }

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                preventStealing: true
                onClicked: {
                    track.forceActiveFocus()
                    root.checked = !root.checked
                    root.toggled(root.checked)
                }
            }

            Keys.onSpacePressed: {
                root.checked = !root.checked
                root.toggled(root.checked)
            }
            focus: true
        }

        Text {
            id: labelText
            text: root.text
            color: root.textColor
            verticalAlignment: Text.AlignVCenter
            anchors.verticalCenter: track.verticalCenter
        }
    }

    Rectangle {
        visible: track.activeFocus
        parent: track
        anchors.fill: parent
        radius: track.radius + 1
        color: "transparent"
        border.color: root.focusColor
        border.width: 1
        anchors.margins: -1
        z: 10
    }
}
