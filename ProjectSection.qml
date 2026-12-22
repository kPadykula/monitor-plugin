import QtQuick
import qs.Ui
import qs.Commons
import qs.Commons as Commons
import "Model.js" as Model

// Extend, duplicate, or one monitor only, as Win+P does on Windows.
Column {
  id: part
  required property var plugin
  readonly property var strings: part.plugin.translations
  width: parent.width
  spacing: Style.space(10)
  visible: part.plugin.displays.length > 1

  PanelSectionHeader {
    text: part.strings.t("project")
    foreground: part.plugin.bar.foreground
    fontFamily: part.plugin.bar.fontFamily
  }

  Grid {
    id: choices
    width: parent.width
    columns: 2
    spacing: Style.spacing.xs
    readonly property real cellWidth: (width - spacing) / columns

    Repeater {
      model: part.plugin.projectChoices

      OptionPill {
        plugin: part.plugin
        required property var modelData
        required property int index

        section: "project"
        optionIndex: index
        width: choices.cellWidth
        text: modelData.label
        active: Model.projectMode(part.plugin.displays) === modelData.id
        onClicked: part.plugin.project(modelData.id)
      }
    }
  }
}
