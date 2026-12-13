"""Manual learnings for the PySide6 backend extraction pipeline."""

from __future__ import annotations

from dataclasses import replace

from frozendict import frozendict

from pyrolyze.backends.model import (
    AccessorKind,
    EventPayloadPolicy,
    PropMode,
    UiPropSpec,
    FillPolicy,
    MethodMode,
    TypeRef,
    UiEventLearning,
    UiMethodLearning,
    UiMountParamLearning,
    UiMountPointLearning,
    UiPropLearning,
    UiWidgetLearning,
)

LEARNINGS: frozendict[str, UiWidgetLearning] = frozendict(
    {
        "QAbstractButton": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QAbstractItemView": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    # The view's selection model is replaced whenever its model is
                    # set; the Qt engine follows the replacement (see
                    # ``PySide6WidgetEngine._connect_event_signal``).
                    "on_currentRowChanged": UiEventLearning(
                        signal_name="currentRowChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtCore.QModelIndex", "PySide6.QtCore.QModelIndex"),
                        source_path=("selectionModel",),
                    ),
                    "on_selectionChanged": UiEventLearning(
                        signal_name="selectionChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtCore.QItemSelection", "PySide6.QtCore.QItemSelection"),
                        source_path=("selectionModel",),
                    ),
                    "on_activated": UiEventLearning(
                        signal_name="activated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QModelIndex",),
                    ),
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QModelIndex",),
                    ),
                    "on_doubleClicked": UiEventLearning(
                        signal_name="doubleClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QModelIndex",),
                    ),
                    "on_entered": UiEventLearning(
                        signal_name="entered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QModelIndex",),
                    ),
                    "on_pressed": UiEventLearning(
                        signal_name="pressed",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QModelIndex",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QAbstractPrintDialog": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFromTo": UiMethodLearning(
                        source_props=("from_to_from_page", "from_to_to_page"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinMax": UiMethodLearning(
                        source_props=("min_max_minimum", "min_max_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QAbstractScrollArea": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QAbstractSlider": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRepeatAction": UiMethodLearning(
                        source_props=("repeat_action_action", "repeat_action_threshold_time", "repeat_action_repeat_time"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QAbstractSpinBox": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QAction": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_triggered": UiEventLearning(
                        signal_name="triggered",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_toggled": UiEventLearning(
                        signal_name="toggled",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_hovered": UiEventLearning(
                        signal_name="hovered",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            )
        ),
        "QCalendarWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_selectionChanged": UiEventLearning(
                        signal_name="selectionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_activated": UiEventLearning(
                        signal_name="activated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_currentPageChanged": UiEventLearning(
                        signal_name="currentPageChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setCurrentPage": UiMethodLearning(
                        source_props=("current_page_year", "current_page_month"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateRange": UiMethodLearning(
                        source_props=("date_range_minimum", "date_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateTextFormat": UiMethodLearning(
                        source_props=("date_text_format_date", "date_text_format_format"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setWeekdayTextFormat": UiMethodLearning(
                        source_props=("weekday_text_format_day_of_week", "weekday_text_format_format"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QChartView": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOptimizationFlag": UiMethodLearning(
                        source_props=("optimization_flag_flag", "optimization_flag_enabled"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRenderHint": UiMethodLearning(
                        source_props=("render_hint_hint", "render_hint_enabled"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSceneRect": UiMethodLearning(
                        source_props=("scene_rect_x", "scene_rect_y", "scene_rect_width", "scene_rect_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTransform": UiMethodLearning(
                        source_props=("transform_matrix", "transform_combine"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QCheckBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_toggled": UiEventLearning(
                        signal_name="toggled",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_pressed": UiEventLearning(
                        signal_name="pressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_released": UiEventLearning(
                        signal_name="released",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_checkStateChanged": UiEventLearning(
                        signal_name="checkStateChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.Qt.CheckState",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QColorDialog": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_colorSelected": UiEventLearning(
                        signal_name="colorSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtGui.QColor",),
                    ),
                    "on_currentColorChanged": UiEventLearning(
                        signal_name="currentColorChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtGui.QColor",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setCustomColor": UiMethodLearning(
                        source_props=("custom_color_index", "custom_color_color"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setStandardColor": UiMethodLearning(
                        source_props=("standard_color_index", "standard_color_color"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QColumnView": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QComboBox": UiWidgetLearning(
            # Keeps a currentIndex set before addItems populates the options (QT-5).
            mounted_type_name="pyrolyze_qt6.mount_adapters.QComboBoxMount",
            event_learnings=frozendict({
                "on_currentTextChanged": UiEventLearning(
                    signal_name="currentTextChanged",
                    payload_policy=EventPayloadPolicy.FIRST_ARG,
                ),
                "on_currentIndexChanged": UiEventLearning(
                    signal_name="currentIndexChanged",
                    payload_policy=EventPayloadPolicy.FIRST_ARG,
                ),
                "on_activated": UiEventLearning(
                    signal_name="activated",
                    payload_policy=EventPayloadPolicy.FIRST_ARG,
                ),
                "on_textActivated": UiEventLearning(
                    signal_name="textActivated",
                    payload_policy=EventPayloadPolicy.FIRST_ARG,
                ),
                "on_editTextChanged": UiEventLearning(
                    signal_name="editTextChanged",
                    payload_policy=EventPayloadPolicy.FIRST_ARG,
                    arg_types=("str",),
                ),
                "on_highlighted": UiEventLearning(
                    signal_name="highlighted",
                    payload_policy=EventPayloadPolicy.FIRST_ARG,
                    arg_types=("int",),
                ),
                "on_textHighlighted": UiEventLearning(
                    signal_name="textHighlighted",
                    payload_policy=EventPayloadPolicy.FIRST_ARG,
                    arg_types=("str",),
                ),
            }),
            method_learnings=frozendict(
                {
                    "addItems": UiMethodLearning(
                        # Qt appends; replacing options must create a fresh widget.
                        source_props=("items",),
                        mode=MethodMode.CREATE_ONLY_REMOUNT,
                        constructor_equivalent=False,
                    ),
                    "setCurrentText": UiMethodLearning(
                        source_props=("currentText",),
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemData": UiMethodLearning(
                        source_props=("item_data_index", "item_data_value", "item_data_role"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemIcon": UiMethodLearning(
                        source_props=("item_icon_index", "item_icon_icon"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemText": UiMethodLearning(
                        source_props=("item_text_index", "item_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QCommandLinkButton": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDateEdit": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_userDateChanged": UiEventLearning(
                        signal_name="userDateChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QDate",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateRange": UiMethodLearning(
                        source_props=("date_range_minimum", "date_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateTimeRange": UiMethodLearning(
                        source_props=("date_time_range_minimum", "date_time_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTimeRange": UiMethodLearning(
                        source_props=("time_range_minimum", "time_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDateTimeEdit": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_dateTimeChanged": UiEventLearning(
                        signal_name="dateTimeChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_dateChanged": UiEventLearning(
                        signal_name="dateChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_timeChanged": UiEventLearning(
                        signal_name="timeChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_editingFinished": UiEventLearning(
                        signal_name="editingFinished",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateRange": UiMethodLearning(
                        source_props=("date_range_minimum", "date_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateTimeRange": UiMethodLearning(
                        source_props=("date_time_range_minimum", "date_time_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTimeRange": UiMethodLearning(
                        source_props=("time_range_minimum", "time_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDesignerActionEditorInterface": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDesignerFormWindowInterface": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setLayoutDefault": UiMethodLearning(
                        source_props=("layout_default_margin", "layout_default_spacing"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setLayoutFunction": UiMethodLearning(
                        source_props=("layout_function_margin", "layout_function_spacing"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDesignerObjectInspectorInterface": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDesignerPropertyEditorInterface": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setPropertyValue": UiMethodLearning(
                        source_props=("property_value_name", "property_value_value", "property_value_changed"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDesignerWidgetBoxInterface": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDial": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_valueChanged": UiEventLearning(
                        signal_name="valueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_sliderMoved": UiEventLearning(
                        signal_name="sliderMoved",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_sliderPressed": UiEventLearning(
                        signal_name="sliderPressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_sliderReleased": UiEventLearning(
                        signal_name="sliderReleased",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRepeatAction": UiMethodLearning(
                        source_props=("repeat_action_action", "repeat_action_threshold_time", "repeat_action_repeat_time"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDialog": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_accepted": UiEventLearning(
                        signal_name="accepted",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_rejected": UiEventLearning(
                        signal_name="rejected",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_finished": UiEventLearning(
                        signal_name="finished",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDialogButtonBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_accepted": UiEventLearning(
                        signal_name="accepted",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_rejected": UiEventLearning(
                        signal_name="rejected",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_helpRequested": UiEventLearning(
                        signal_name="helpRequested",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDockWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_visibilityChanged": UiEventLearning(
                        signal_name="visibilityChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_topLevelChanged": UiEventLearning(
                        signal_name="topLevelChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_dockLocationChanged": UiEventLearning(
                        signal_name="dockLocationChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.Qt.DockWidgetArea",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QDoubleSpinBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_valueChanged": UiEventLearning(
                        signal_name="valueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_editingFinished": UiEventLearning(
                        signal_name="editingFinished",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_textChanged": UiEventLearning(
                        signal_name="textChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QErrorMessage": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QFileDialog": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentChanged": UiEventLearning(
                        signal_name="currentChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                    "on_directoryEntered": UiEventLearning(
                        signal_name="directoryEntered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                    "on_fileSelected": UiEventLearning(
                        signal_name="fileSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                    "on_filesSelected": UiEventLearning(
                        signal_name="filesSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("list[str]",),
                    ),
                    "on_filterSelected": UiEventLearning(
                        signal_name="filterSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setLabelText": UiMethodLearning(
                        source_props=("label_text_label", "label_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QFocusFrame": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QFontComboBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentFontChanged": UiEventLearning(
                        signal_name="currentFontChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDisplayFont": UiMethodLearning(
                        source_props=("display_font_font_family", "display_font_font"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemData": UiMethodLearning(
                        source_props=("item_data_index", "item_data_value", "item_data_role"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemIcon": UiMethodLearning(
                        source_props=("item_icon_index", "item_icon_icon"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemText": UiMethodLearning(
                        source_props=("item_text_index", "item_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setSampleTextForFont": UiMethodLearning(
                        source_props=("sample_text_for_font_font_family", "sample_text_for_font_sample_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSampleTextForSystem": UiMethodLearning(
                        source_props=("sample_text_for_system_writing_system", "sample_text_for_system_sample_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QFontDialog": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentFontChanged": UiEventLearning(
                        signal_name="currentFontChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtGui.QFont",),
                    ),
                    "on_fontSelected": UiEventLearning(
                        signal_name="fontSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtGui.QFont",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QFrame": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QGraphicsView": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOptimizationFlag": UiMethodLearning(
                        source_props=("optimization_flag_flag", "optimization_flag_enabled"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRenderHint": UiMethodLearning(
                        source_props=("render_hint_hint", "render_hint_enabled"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSceneRect": UiMethodLearning(
                        source_props=("scene_rect_x", "scene_rect_y", "scene_rect_width", "scene_rect_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTransform": UiMethodLearning(
                        source_props=("transform_matrix", "transform_combine"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QGroupBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_toggled": UiEventLearning(
                        signal_name="toggled",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QHBoxLayout": UiWidgetLearning(
            prop_learnings=frozendict(
                {
                    "parent": UiPropLearning(
                        signature_annotation=TypeRef(expr="PySide6.QtWidgets.QWidget | None"),
                        signature_default_repr="...",
                    ),
                }
            )
        ),
        "QHeaderView": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_sectionClicked": UiEventLearning(
                        signal_name="sectionClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_sectionDoubleClicked": UiEventLearning(
                        signal_name="sectionDoubleClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_sectionMoved": UiEventLearning(
                        signal_name="sectionMoved",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("int", "int", "int"),
                    ),
                    "on_sectionResized": UiEventLearning(
                        signal_name="sectionResized",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("int", "int", "int"),
                    ),
                    "on_sortIndicatorChanged": UiEventLearning(
                        signal_name="sortIndicatorChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("int", "PySide6.QtCore.Qt.SortOrder"),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setSectionHidden": UiMethodLearning(
                        source_props=("section_hidden_logical_index", "section_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSectionResizeMode": UiMethodLearning(
                        source_props=("section_resize_mode_logical_index", "section_resize_mode_mode"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSortIndicator": UiMethodLearning(
                        source_props=("sort_indicator_logical_index", "sort_indicator_order"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QHelpContentWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_linkActivated": UiEventLearning(
                        signal_name="linkActivated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QUrl",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnHidden": UiMethodLearning(
                        source_props=("column_hidden_column", "column_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnWidth": UiMethodLearning(
                        source_props=("column_width_column", "column_width_width"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QHelpFilterSettingsWidget": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QHelpIndexWidget": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRowHidden": UiMethodLearning(
                        source_props=("row_hidden_row", "row_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QHelpSearchQueryWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_search": UiEventLearning(
                        signal_name="search",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QHelpSearchResultWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_requestShowLink": UiEventLearning(
                        signal_name="requestShowLink",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QUrl",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QInputDialog": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_doubleValueChanged": UiEventLearning(
                        signal_name="doubleValueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("float",),
                    ),
                    "on_doubleValueSelected": UiEventLearning(
                        signal_name="doubleValueSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("float",),
                    ),
                    "on_intValueChanged": UiEventLearning(
                        signal_name="intValueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_intValueSelected": UiEventLearning(
                        signal_name="intValueSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_textValueChanged": UiEventLearning(
                        signal_name="textValueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                    "on_textValueSelected": UiEventLearning(
                        signal_name="textValueSelected",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDoubleRange": UiMethodLearning(
                        source_props=("double_range_minimum", "double_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setIntRange": UiMethodLearning(
                        source_props=("int_range_minimum", "int_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QKeySequenceEdit": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_keySequenceChanged": UiEventLearning(
                        signal_name="keySequenceChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_editingFinished": UiEventLearning(
                        signal_name="editingFinished",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QLCDNumber": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_overflow": UiEventLearning(
                        signal_name="overflow",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QLabel": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_linkActivated": UiEventLearning(
                        signal_name="linkActivated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_linkHovered": UiEventLearning(
                        signal_name="linkHovered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QLineEdit": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTextMargins": UiMethodLearning(
                        source_props=("text_margins_left", "text_margins_top", "text_margins_right", "text_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            ),
            event_learnings=frozendict(
                {
                    "on_textChanged": UiEventLearning(
                        signal_name="textChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_textEdited": UiEventLearning(
                        signal_name="textEdited",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_returnPressed": UiEventLearning(
                        signal_name="returnPressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_editingFinished": UiEventLearning(
                        signal_name="editingFinished",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_cursorPositionChanged": UiEventLearning(
                        signal_name="cursorPositionChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("int", "int"),
                    ),
                    "on_inputRejected": UiEventLearning(
                        signal_name="inputRejected",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_selectionChanged": UiEventLearning(
                        signal_name="selectionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
        ),
        "QListView": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRowHidden": UiMethodLearning(
                        source_props=("row_hidden_row", "row_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QListWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentRowChanged": UiEventLearning(
                        signal_name="currentRowChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_currentTextChanged": UiEventLearning(
                        signal_name="currentTextChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_itemSelectionChanged": UiEventLearning(
                        signal_name="itemSelectionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_currentItemChanged": UiEventLearning(
                        signal_name="currentItemChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtWidgets.QListWidgetItem", "PySide6.QtWidgets.QListWidgetItem"),
                    ),
                    "on_itemActivated": UiEventLearning(
                        signal_name="itemActivated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QListWidgetItem",),
                    ),
                    "on_itemChanged": UiEventLearning(
                        signal_name="itemChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QListWidgetItem",),
                    ),
                    "on_itemClicked": UiEventLearning(
                        signal_name="itemClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QListWidgetItem",),
                    ),
                    "on_itemDoubleClicked": UiEventLearning(
                        signal_name="itemDoubleClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QListWidgetItem",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRowHidden": UiMethodLearning(
                        source_props=("row_hidden_row", "row_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QMainWindow": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_tabifiedDockWidgetActivated": UiEventLearning(
                        signal_name="tabifiedDockWidgetActivated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QDockWidget",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setCorner": UiMethodLearning(
                        source_props=("corner_corner", "corner_area"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabPosition": UiMethodLearning(
                        source_props=("tab_position_areas", "tab_position_tab_position"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QMdiArea": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_subWindowActivated": UiEventLearning(
                        signal_name="subWindowActivated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QMdiSubWindow",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QMdiSubWindow": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_aboutToActivate": UiEventLearning(
                        signal_name="aboutToActivate",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_windowStateChanged": UiEventLearning(
                        signal_name="windowStateChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtCore.Qt.WindowStates", "PySide6.QtCore.Qt.WindowStates"),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QMenu": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_triggered": UiEventLearning(
                        signal_name="triggered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_hovered": UiEventLearning(
                        signal_name="hovered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_aboutToShow": UiEventLearning(
                        signal_name="aboutToShow",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_aboutToHide": UiEventLearning(
                        signal_name="aboutToHide",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QMenuBar": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_triggered": UiEventLearning(
                        signal_name="triggered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_hovered": UiEventLearning(
                        signal_name="hovered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QMessageBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_buttonClicked": UiEventLearning(
                        signal_name="buttonClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QAbstractButton",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setButtonText": UiMethodLearning(
                        source_props=("button_text_button", "button_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QOpenGLWidget": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPageSetupDialog": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPdfPageSelector": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentPageChanged": UiEventLearning(
                        signal_name="currentPageChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPdfView": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPlainTextEdit": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_textChanged": UiEventLearning(
                        signal_name="textChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_blockCountChanged": UiEventLearning(
                        signal_name="blockCountChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_copyAvailable": UiEventLearning(
                        signal_name="copyAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_cursorPositionChanged": UiEventLearning(
                        signal_name="cursorPositionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_modificationChanged": UiEventLearning(
                        signal_name="modificationChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_redoAvailable": UiEventLearning(
                        signal_name="redoAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_selectionChanged": UiEventLearning(
                        signal_name="selectionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_undoAvailable": UiEventLearning(
                        signal_name="undoAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPrintDialog": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFromTo": UiMethodLearning(
                        source_props=("from_to_from_page", "from_to_to_page"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinMax": UiMethodLearning(
                        source_props=("min_max_minimum", "min_max_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPrintPreviewDialog": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_paintRequested": UiEventLearning(
                        signal_name="paintRequested",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtPrintSupport.QPrinter",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPrintPreviewWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_paintRequested": UiEventLearning(
                        signal_name="paintRequested",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtPrintSupport.QPrinter",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QProgressBar": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_valueChanged": UiEventLearning(
                        signal_name="valueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QProgressDialog": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_canceled": UiEventLearning(
                        signal_name="canceled",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QPushButton": UiWidgetLearning(
            prop_learnings=frozendict(
                {
                    "icon": UiPropLearning(public=False),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            ),
            event_learnings=frozendict(
                {
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_toggled": UiEventLearning(
                        signal_name="toggled",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_pressed": UiEventLearning(
                        signal_name="pressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_released": UiEventLearning(
                        signal_name="released",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
        ),
        "QQuickWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_statusChanged": UiEventLearning(
                        signal_name="statusChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtQuickWidgets.QQuickWidget.Status",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContent": UiMethodLearning(
                        source_props=("content_url", "content_component", "content_item"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QRadioButton": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_toggled": UiEventLearning(
                        signal_name="toggled",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_pressed": UiEventLearning(
                        signal_name="pressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_released": UiEventLearning(
                        signal_name="released",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QRhiWidget": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedColorBufferSize": UiMethodLearning(
                        source_props=("fixed_color_buffer_size_width", "fixed_color_buffer_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QRubberBand": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QScrollArea": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QScrollBar": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_valueChanged": UiEventLearning(
                        signal_name="valueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_sliderMoved": UiEventLearning(
                        signal_name="sliderMoved",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_sliderPressed": UiEventLearning(
                        signal_name="sliderPressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_sliderReleased": UiEventLearning(
                        signal_name="sliderReleased",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRepeatAction": UiMethodLearning(
                        source_props=("repeat_action_action", "repeat_action_threshold_time", "repeat_action_repeat_time"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QSizeGrip": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QSlider": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_valueChanged": UiEventLearning(
                        signal_name="valueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_sliderMoved": UiEventLearning(
                        signal_name="sliderMoved",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_sliderPressed": UiEventLearning(
                        signal_name="sliderPressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_sliderReleased": UiEventLearning(
                        signal_name="sliderReleased",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRepeatAction": UiMethodLearning(
                        source_props=("repeat_action_action", "repeat_action_threshold_time", "repeat_action_repeat_time"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QSpinBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_valueChanged": UiEventLearning(
                        signal_name="valueChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_editingFinished": UiEventLearning(
                        signal_name="editingFinished",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_textChanged": UiEventLearning(
                        signal_name="textChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRange": UiMethodLearning(
                        # minimum/maximum stay plain props applied in authored order, so a
                        # range set before value is in place when value is applied (QT-5).
                        source_props=("range_min", "range_max"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QSplashScreen": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QSplitter": UiWidgetLearning(
            # Child-based tab, toolbar and splitter mounts (QT-5).
            mounted_type_name="pyrolyze_qt6.mount_adapters.QSplitterMount",
            mount_point_learnings=frozendict({
                "widget": UiMountPointLearning(
                    param_learnings=frozendict({
                        "stretch": UiMountParamLearning(
                            keyed=False, annotation=TypeRef("int | None"), default_repr="None",
                        ),
                    }),
                ),
            }),
            event_learnings=frozendict(
                {
                    "on_splitterMoved": UiEventLearning(
                        signal_name="splitterMoved",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setStretchFactor": UiMethodLearning(
                        source_props=("stretch_factor_index", "stretch_factor_stretch"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QSplitterHandle": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QStackedWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentChanged": UiEventLearning(
                        signal_name="currentChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QStatusBar": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_messageChanged": UiEventLearning(
                        signal_name="messageChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QSvgWidget": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTabBar": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentChanged": UiEventLearning(
                        signal_name="currentChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_tabCloseRequested": UiEventLearning(
                        signal_name="tabCloseRequested",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_tabBarClicked": UiEventLearning(
                        signal_name="tabBarClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_tabBarDoubleClicked": UiEventLearning(
                        signal_name="tabBarDoubleClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_tabMoved": UiEventLearning(
                        signal_name="tabMoved",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("int", "int"),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setAccessibleTabName": UiMethodLearning(
                        source_props=("accessible_tab_name_index", "accessible_tab_name_name"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabData": UiMethodLearning(
                        source_props=("tab_data_index", "tab_data_data"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabEnabled": UiMethodLearning(
                        source_props=("tab_enabled_index", "tab_enabled_enabled"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabIcon": UiMethodLearning(
                        source_props=("tab_icon_index", "tab_icon_icon"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabText": UiMethodLearning(
                        source_props=("tab_text_index", "tab_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabTextColor": UiMethodLearning(
                        source_props=("tab_text_color_index", "tab_text_color_color"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabToolTip": UiMethodLearning(
                        source_props=("tab_tool_tip_index", "tab_tool_tip_tip"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabVisible": UiMethodLearning(
                        source_props=("tab_visible_index", "tab_visible_visible"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabWhatsThis": UiMethodLearning(
                        source_props=("tab_whats_this_index", "tab_whats_this_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTabWidget": UiWidgetLearning(
            # Child-based tab, toolbar and splitter mounts (QT-5).
            mounted_type_name="pyrolyze_qt6.mount_adapters.QTabWidgetMount",
            event_learnings=frozendict(
                {
                    "on_currentChanged": UiEventLearning(
                        signal_name="currentChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_tabCloseRequested": UiEventLearning(
                        signal_name="tabCloseRequested",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_tabBarClicked": UiEventLearning(
                        signal_name="tabBarClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_tabBarDoubleClicked": UiEventLearning(
                        signal_name="tabBarDoubleClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabEnabled": UiMethodLearning(
                        source_props=("tab_enabled_index", "tab_enabled_enabled"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabIcon": UiMethodLearning(
                        source_props=("tab_icon_index", "tab_icon_icon"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabText": UiMethodLearning(
                        source_props=("tab_text_index", "tab_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabToolTip": UiMethodLearning(
                        source_props=("tab_tool_tip_index", "tab_tool_tip_tip"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabVisible": UiMethodLearning(
                        source_props=("tab_visible_index", "tab_visible_visible"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTabWhatsThis": UiMethodLearning(
                        source_props=("tab_whats_this_index", "tab_whats_this_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTableView": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnHidden": UiMethodLearning(
                        source_props=("column_hidden_column", "column_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnWidth": UiMethodLearning(
                        source_props=("column_width_column", "column_width_width"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRowHeight": UiMethodLearning(
                        source_props=("row_height_row", "row_height_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRowHidden": UiMethodLearning(
                        source_props=("row_hidden_row", "row_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSpan": UiMethodLearning(
                        source_props=("span_row", "span_column", "span_row_span", "span_column_span"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTableWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_cellChanged": UiEventLearning(
                        signal_name="cellChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                    ),
                    "on_cellClicked": UiEventLearning(
                        signal_name="cellClicked",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                    ),
                    "on_currentCellChanged": UiEventLearning(
                        signal_name="currentCellChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                    ),
                    "on_itemSelectionChanged": UiEventLearning(
                        signal_name="itemSelectionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_cellActivated": UiEventLearning(
                        signal_name="cellActivated",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("int", "int"),
                    ),
                    "on_cellDoubleClicked": UiEventLearning(
                        signal_name="cellDoubleClicked",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("int", "int"),
                    ),
                    "on_currentItemChanged": UiEventLearning(
                        signal_name="currentItemChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtWidgets.QTableWidgetItem", "PySide6.QtWidgets.QTableWidgetItem"),
                    ),
                    "on_itemActivated": UiEventLearning(
                        signal_name="itemActivated",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QTableWidgetItem",),
                    ),
                    "on_itemChanged": UiEventLearning(
                        signal_name="itemChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QTableWidgetItem",),
                    ),
                    "on_itemClicked": UiEventLearning(
                        signal_name="itemClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QTableWidgetItem",),
                    ),
                    "on_itemDoubleClicked": UiEventLearning(
                        signal_name="itemDoubleClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QTableWidgetItem",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnHidden": UiMethodLearning(
                        source_props=("column_hidden_column", "column_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnWidth": UiMethodLearning(
                        source_props=("column_width_column", "column_width_width"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setHorizontalHeaderItem": UiMethodLearning(
                        source_props=("horizontal_header_item_column", "horizontal_header_item_item"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItem": UiMethodLearning(
                        source_props=("item_row", "item_column", "item_item"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRangeSelected": UiMethodLearning(
                        source_props=("range_selected_range", "range_selected_select"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRowHeight": UiMethodLearning(
                        source_props=("row_height_row", "row_height_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setRowHidden": UiMethodLearning(
                        source_props=("row_hidden_row", "row_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSpan": UiMethodLearning(
                        source_props=("span_row", "span_column", "span_row_span", "span_column_span"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setVerticalHeaderItem": UiMethodLearning(
                        source_props=("vertical_header_item_row", "vertical_header_item_item"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTextBrowser": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_anchorClicked": UiEventLearning(
                        signal_name="anchorClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_sourceChanged": UiEventLearning(
                        signal_name="sourceChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_backwardAvailable": UiEventLearning(
                        signal_name="backwardAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_forwardAvailable": UiEventLearning(
                        signal_name="forwardAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_highlighted": UiEventLearning(
                        signal_name="highlighted",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QUrl",),
                    ),
                    "on_historyChanged": UiEventLearning(
                        signal_name="historyChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSource": UiMethodLearning(
                        source_props=("source_name", "source_type"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTextEdit": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_textChanged": UiEventLearning(
                        signal_name="textChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_copyAvailable": UiEventLearning(
                        signal_name="copyAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_currentCharFormatChanged": UiEventLearning(
                        signal_name="currentCharFormatChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtGui.QTextCharFormat",),
                    ),
                    "on_cursorPositionChanged": UiEventLearning(
                        signal_name="cursorPositionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_redoAvailable": UiEventLearning(
                        signal_name="redoAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_selectionChanged": UiEventLearning(
                        signal_name="selectionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_undoAvailable": UiEventLearning(
                        signal_name="undoAvailable",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTimeEdit": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_userTimeChanged": UiEventLearning(
                        signal_name="userTimeChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QTime",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateRange": UiMethodLearning(
                        source_props=("date_range_minimum", "date_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDateTimeRange": UiMethodLearning(
                        source_props=("date_time_range_minimum", "date_time_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setTimeRange": UiMethodLearning(
                        source_props=("time_range_minimum", "time_range_maximum"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QToolBar": UiWidgetLearning(
            # Child-based tab, toolbar and splitter mounts (QT-5).
            mounted_type_name="pyrolyze_qt6.mount_adapters.QToolBarMount",
            event_learnings=frozendict(
                {
                    "on_actionTriggered": UiEventLearning(
                        signal_name="actionTriggered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_topLevelChanged": UiEventLearning(
                        signal_name="topLevelChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_visibilityChanged": UiEventLearning(
                        signal_name="visibilityChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QToolBox": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentChanged": UiEventLearning(
                        signal_name="currentChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemEnabled": UiMethodLearning(
                        source_props=("item_enabled_index", "item_enabled_enabled"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemIcon": UiMethodLearning(
                        source_props=("item_icon_index", "item_icon_icon"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemText": UiMethodLearning(
                        source_props=("item_text_index", "item_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setItemToolTip": UiMethodLearning(
                        source_props=("item_tool_tip_index", "item_tool_tip_tool_tip"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QToolButton": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_clicked": UiEventLearning(
                        signal_name="clicked",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_toggled": UiEventLearning(
                        signal_name="toggled",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                    "on_pressed": UiEventLearning(
                        signal_name="pressed",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_released": UiEventLearning(
                        signal_name="released",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_triggered": UiEventLearning(
                        signal_name="triggered",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTreeView": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_collapsed": UiEventLearning(
                        signal_name="collapsed",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QModelIndex",),
                    ),
                    "on_expanded": UiEventLearning(
                        signal_name="expanded",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QModelIndex",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnHidden": UiMethodLearning(
                        source_props=("column_hidden_column", "column_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnWidth": UiMethodLearning(
                        source_props=("column_width_column", "column_width_width"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QTreeWidget": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_itemSelectionChanged": UiEventLearning(
                        signal_name="itemSelectionChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_currentItemChanged": UiEventLearning(
                        signal_name="currentItemChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtWidgets.QTreeWidgetItem", "PySide6.QtWidgets.QTreeWidgetItem"),
                    ),
                    "on_itemActivated": UiEventLearning(
                        signal_name="itemActivated",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtWidgets.QTreeWidgetItem", "int"),
                    ),
                    "on_itemChanged": UiEventLearning(
                        signal_name="itemChanged",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtWidgets.QTreeWidgetItem", "int"),
                    ),
                    "on_itemClicked": UiEventLearning(
                        signal_name="itemClicked",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtWidgets.QTreeWidgetItem", "int"),
                    ),
                    "on_itemCollapsed": UiEventLearning(
                        signal_name="itemCollapsed",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QTreeWidgetItem",),
                    ),
                    "on_itemDoubleClicked": UiEventLearning(
                        signal_name="itemDoubleClicked",
                        payload_policy=EventPayloadPolicy.ALL_ARGS,
                        arg_types=("PySide6.QtWidgets.QTreeWidgetItem", "int"),
                    ),
                    "on_itemExpanded": UiEventLearning(
                        signal_name="itemExpanded",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtWidgets.QTreeWidgetItem",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnHidden": UiMethodLearning(
                        source_props=("column_hidden_column", "column_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setColumnWidth": UiMethodLearning(
                        source_props=("column_width_column", "column_width_width"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QUndoView": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setRowHidden": UiMethodLearning(
                        source_props=("row_hidden_row", "row_hidden_hide"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setViewportMargins": UiMethodLearning(
                        source_props=("viewport_margins_left", "viewport_margins_top", "viewport_margins_right", "viewport_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QVBoxLayout": UiWidgetLearning(
            prop_learnings=frozendict(
                {
                    "parent": UiPropLearning(
                        signature_annotation=TypeRef(expr="PySide6.QtWidgets.QWidget | None"),
                        signature_default_repr="...",
                    ),
                }
            )
        ),
        "QVideoWidget": UiWidgetLearning(
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QWebEngineView": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_loadFinished": UiEventLearning(
                        signal_name="loadFinished",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("bool",),
                    ),
                    "on_loadProgress": UiEventLearning(
                        signal_name="loadProgress",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_loadStarted": UiEventLearning(
                        signal_name="loadStarted",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                    "on_titleChanged": UiEventLearning(
                        signal_name="titleChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("str",),
                    ),
                    "on_urlChanged": UiEventLearning(
                        signal_name="urlChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("PySide6.QtCore.QUrl",),
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContent": UiMethodLearning(
                        source_props=("content_data", "content_mime_type", "content_base_url"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setHtml": UiMethodLearning(
                        source_props=("html_html", "html_base_url"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QWizard": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_currentIdChanged": UiEventLearning(
                        signal_name="currentIdChanged",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_customButtonClicked": UiEventLearning(
                        signal_name="customButtonClicked",
                        payload_policy=EventPayloadPolicy.FIRST_ARG,
                        arg_types=("int",),
                    ),
                    "on_helpRequested": UiEventLearning(
                        signal_name="helpRequested",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setButton": UiMethodLearning(
                        source_props=("button_which", "button_button"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setButtonText": UiMethodLearning(
                        source_props=("button_text_which", "button_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setDefaultProperty": UiMethodLearning(
                        source_props=("default_property_class_name", "default_property_property", "default_property_changed_signal"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setField": UiMethodLearning(
                        source_props=("field_name", "field_value"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setOption": UiMethodLearning(
                        source_props=("option_option", "option_on"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setPage": UiMethodLearning(
                        source_props=("page_id", "page_page"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setPixmap": UiMethodLearning(
                        source_props=("pixmap_which", "pixmap_pixmap"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
        "QWizardPage": UiWidgetLearning(
            event_learnings=frozendict(
                {
                    "on_completeChanged": UiEventLearning(
                        signal_name="completeChanged",
                        payload_policy=EventPayloadPolicy.NONE,
                    ),
                }
            ),
            method_learnings=frozendict(
                {
                    "setBaseSize": UiMethodLearning(
                        source_props=("base_size_basew", "base_size_baseh"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setButtonText": UiMethodLearning(
                        source_props=("button_text_which", "button_text_text"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setContentsMargins": UiMethodLearning(
                        source_props=("contents_margins_left", "contents_margins_top", "contents_margins_right", "contents_margins_bottom"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setField": UiMethodLearning(
                        source_props=("field_name", "field_value"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setFixedSize": UiMethodLearning(
                        source_props=("fixed_size_width", "fixed_size_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setGeometry": UiMethodLearning(
                        source_props=("geometry_x", "geometry_y", "geometry_width", "geometry_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setMaximumSize": UiMethodLearning(
                        source_props=("maximumWidth", "maximumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setMinimumSize": UiMethodLearning(
                        source_props=("minimumWidth", "minimumHeight"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=True,
                    ),
                    "setPixmap": UiMethodLearning(
                        source_props=("pixmap_which", "pixmap_pixmap"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutAutoRepeat": UiMethodLearning(
                        source_props=("shortcut_auto_repeat_id", "shortcut_auto_repeat_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setShortcutEnabled": UiMethodLearning(
                        source_props=("shortcut_enabled_id", "shortcut_enabled_enable"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizeIncrement": UiMethodLearning(
                        source_props=("size_increment_width", "size_increment_height"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                    "setSizePolicy": UiMethodLearning(
                        source_props=("size_policy_horizontal", "size_policy_vertical"),
                        fill_policy=FillPolicy.RETAIN_EFFECTIVE,
                        mode=MethodMode.CREATE_UPDATE,
                        constructor_equivalent=False,
                    ),
                }
            )
        ),
    }
)


def _motion_learning(name: str, learning: UiWidgetLearning) -> UiWidgetLearning:
    # The accepted Qt catalogue's widget families have a writable palette.
    # Stacked pages and actions have no continuous child placement route.
    if name in {"QAction", "QWidgetAction", "QLayout", "QStackedLayout"}:
        return learning
    if name in {"QBoxLayout", "QVBoxLayout", "QHBoxLayout", "QFormLayout", "QGridLayout"}:
        recipes = "LayoutMotion"
    elif name in {"QAbstractButton", "QPushButton", "QCheckBox", "QRadioButton",
                  "QToolButton", "QCommandLinkButton"}:
        recipes = "ButtonMotion | _motion.BackgroundMotion"
    else:
        recipes = "BackgroundMotion"
    motion = UiPropSpec(
        name="motion", annotation=TypeRef(f"_motion.{recipes} | _motion.Motion"),
        mode=PropMode.CREATE_UPDATE, setter_kind=AccessorKind.PYTHON_PROPERTY,
    )
    return replace(learning, extra_props=frozendict({**learning.extra_props, "motion": motion}))


LEARNINGS = frozendict({
    name: _motion_learning(name, learning)
    for name, learning in {
        **dict.fromkeys(("QWidget", "QGridLayout", "QFormLayout", "QBoxLayout"), UiWidgetLearning()),
        **LEARNINGS,
    }.items()
})
