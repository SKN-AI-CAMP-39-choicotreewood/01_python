import calendar
import csv
import json
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from string import punctuation
from tempfile import NamedTemporaryFile
from threading import Lock
from uuid import uuid4

import streamlit as st


CSV_PATH = Path(__file__).resolve().with_name("todo_list.csv")
CSV_FIELDS = ("id", "date", "title", "completed", "priority", "tags")
PRIORITIES = ("일반", "중요", "긴급")
DEFAULT_TAGS = ("개인", "회사", "친구", "가족")
WEEKDAYS = ("월", "화", "수", "목", "금", "토", "일")
KST = timezone(timedelta(hours=9))
MIN_DATE = date(1900, 1, 1)
MAX_DATE = date(2100, 12, 31)
STORAGE_ERRORS = (OSError, ValueError, csv.Error)
MARKDOWN_ESCAPES = str.maketrans({char: "\\" + char for char in punctuation})
APP_STYLES = """
<style>
    .stMainBlockContainer {
        max-width: 70rem;
        padding-top: 2.75rem;
    }
    .st-key-task-list-active {
        border-color: #ff9900;
    }
    .st-key-task-list-active, .st-key-task-list-today, .st-key-task-list-tomorrow {
        padding: 1rem;
        border-radius: .875rem;
    }
    [class*="st-key-task-done-"] {
        background-color: color-mix(in srgb, #808080 16%, transparent);
    }
    [class*="st-key-task-done-"] [data-testid="stCheckbox"] p {
        text-decoration: line-through;
    }
    .task-labels {
        display: flex;
        flex-wrap: wrap;
        gap: .375rem;
        font-size: .8rem;
    }
    .task-label {
        border-radius: 1rem;
        padding: .15rem .6rem;
        background-color: color-mix(in srgb, #808080 17%, transparent);
        overflow-wrap: anywhere;
    }
    .task-label--important {
        background-color: color-mix(in srgb, #e9a52a 25%, transparent);
    }
    .task-label--urgent {
        background-color: color-mix(in srgb, #e35a59 23%, transparent);
    }
    .calendar-weekday {
        text-align: center;
        font-size: .85rem;
        font-weight: 600;
    }
    .calendar-month {
        margin: 0;
        text-align: center;
        font-size: 1.15rem;
        font-weight: 650;
    }
    .st-key-calendar-today button[data-testid="stBaseButton-secondary"] {
        border-color: #f88603;
    }
    @media (max-width: 640px) {
        .stMainBlockContainer { padding-top: 2.25rem; }
        .st-key-calendar-grid [data-testid="stHorizontalBlock"],
        .st-key-calendar-nav [data-testid="stHorizontalBlock"] {
            flex-wrap: nowrap;
            gap: .25rem;
        }
        .st-key-calendar-grid [data-testid="stColumn"],
        .st-key-calendar-nav [data-testid="stColumn"] {
            flex: 1 1 0 !important;
            min-width: 0;
        }
        .st-key-calendar-grid button { padding-inline: .125rem; }
    }
</style>
"""


@dataclass(frozen=True)
class Task:
    id: str
    day: date
    title: str
    completed: bool
    priority: str
    tags: tuple[str, ...]


@st.cache_resource(show_spinner=False)
def storage_lock():
    return Lock()


def load_tasks():
    try:
        source = CSV_PATH.open("r", encoding="utf-8-sig", newline="")
    except FileNotFoundError:
        return {}

    tasks = {}
    with source:
        reader = csv.DictReader(source, strict=True)
        if not reader.fieldnames or not set(CSV_FIELDS).issubset(reader.fieldnames):
            raise ValueError("CSV 열 이름을 확인해 주세요.")

        for row in reader:
            try:
                task_id = row["id"]
                tags = json.loads(row["tags"])
                if (
                    not task_id
                    or task_id in tasks
                    or not row["title"]
                    or row["completed"] not in {"0", "1"}
                    or row["priority"] not in PRIORITIES
                    or not isinstance(tags, list)
                    or not all(isinstance(tag, str) for tag in tags)
                ):
                    raise ValueError
                tasks[task_id] = Task(
                    id=task_id,
                    day=date.fromisoformat(row["date"]),
                    title=row["title"],
                    completed=row["completed"] == "1",
                    priority=row["priority"],
                    tags=tuple(tags),
                )
            except (TypeError, ValueError) as error:
                raise ValueError(f"CSV {reader.line_num}번째 줄의 할 일을 확인해 주세요.") from error
    return tasks


def write_tasks(tasks):
    temp_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8-sig", newline="", dir=CSV_PATH.parent, delete=False
        ) as temp_file:
            temp_path = Path(temp_file.name)
            writer = csv.DictWriter(temp_file, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for task in tasks.values():
                writer.writerow({
                    "id": task.id,
                    "date": task.day.isoformat(),
                    "title": task.title,
                    "completed": int(task.completed),
                    "priority": task.priority,
                    "tags": json.dumps(task.tags, ensure_ascii=False),
                })
        temp_path.replace(CSV_PATH)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def save_change(task_id, *, new_task=None, **changes):
    try:
        with storage_lock():
            tasks = load_tasks()
            if new_task is not None:
                tasks[task_id] = new_task
            elif task_id not in tasks:
                raise ValueError("다른 탭에서 이 할 일을 삭제했습니다.")
            elif changes:
                tasks[task_id] = replace(tasks[task_id], **changes)
            else:
                del tasks[task_id]
            write_tasks(tasks)
    except STORAGE_ERRORS as error:
        st.session_state["save_error"] = str(error)
        return False
    return True


def date_label(day):
    return f"{day.year}년 {day.month}월 {day.day}일 ({WEEKDAYS[day.weekday()]})"


def select_day(day):
    st.session_state["selected_day"] = day
    st.session_state["date_picker"] = day
    st.session_state["calendar_month"] = day.replace(day=1)
    st.session_state["editing_task"] = None


def use_date_picker():
    select_day(st.session_state["date_picker"] or st.session_state["selected_day"])


def change_calendar_month(offset):
    month = st.session_state["calendar_month"]
    if offset < 0:
        shifted = month - timedelta(days=1)
    else:
        shifted = month.replace(day=28) + timedelta(days=4)
    st.session_state["calendar_month"] = shifted.replace(day=1)


def set_editing_task(task_id):
    st.session_state["editing_task"] = task_id


def toggle_task(task_id):
    save_change(task_id, completed=st.session_state[f"done_{task_id}"])


def delete_task(task_id):
    if save_change(task_id) and st.session_state["editing_task"] == task_id:
        set_editing_task(None)


def submit_task(prefix, task_id):
    state = st.session_state
    title = state[f"{prefix}_title"].strip()
    if not title:
        state["empty_title_form"] = prefix
        return

    priority = state[f"{prefix}_priority"]
    tags = tuple(dict.fromkeys(
        tag.strip() for tag in state[f"{prefix}_tags"] if tag.strip()
    ))
    if task_id is None:
        task = Task(uuid4().hex, state["selected_day"], title, False, priority, tags)
        if save_change(task.id, new_task=task):
            state[f"{prefix}_title"] = ""
            state[f"{prefix}_priority"] = PRIORITIES[0]
            state[f"{prefix}_tags"] = []
    else:
        day = state[f"{prefix}_date"]
        if day is None:
            state["empty_date_form"] = prefix
            return
        if save_change(task_id, day=day, title=title, priority=priority, tags=tags):
            set_editing_task(None)


def show_completion(tasks, today):
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    periods = (
        ("오늘", [task for task in tasks if task.day == today]),
        ("이번 주", [task for task in tasks if week_start <= task.day <= week_end]),
        ("이번 달", [task for task in tasks if task.day.replace(day=1) == today.replace(day=1)]),
    )
    for column, (label, period_tasks) in zip(st.columns(3), periods):
        completed = sum(task.completed for task in period_tasks)
        total = len(period_tasks)
        rate = f"{completed / total:.0%}" if total else "0%"
        with column.container(border=True):
            st.metric(label, rate)
            st.caption(f"{total}개 중 {completed}개 완료")


def show_task_form(tag_options, task=None):
    prefix = f"edit_{task.id}" if task else "add"
    task_id = task.id if task else None
    editing = task is not None
    with st.form(prefix, border=not editing):
        if editing:
            title_column = priority_column = tags_column = st.container()
        else:
            st.markdown(f"**{date_label(st.session_state['selected_day'])}에 추가**")
            title_column, priority_column, tags_column = st.columns([3, 1.2, 2])

        title_column.text_input(
            "할 일", value=task.title if editing else "", key=f"{prefix}_title",
            placeholder="예: 주간 보고서 작성",
        )
        priority_column.selectbox(
            "중요도", PRIORITIES, index=PRIORITIES.index(task.priority) if editing else 0,
            key=f"{prefix}_priority",
        )
        tags_column.multiselect(
            "태그", tag_options, default=list(task.tags) if editing else None,
            accept_new_options=True, placeholder="선택하거나 직접 입력", key=f"{prefix}_tags",
        )
        if editing:
            st.date_input(
                "할 일 날짜", value=task.day, min_value=MIN_DATE, max_value=MAX_DATE,
                format="YYYY-MM-DD", key=f"{prefix}_date",
            )

        if st.session_state.get("empty_title_form") == prefix:
            st.session_state.pop("empty_title_form")
            st.warning("할 일 내용을 입력해 주세요.")
        if st.session_state.get("empty_date_form") == prefix:
            st.session_state.pop("empty_date_form")
            st.warning("할 일 날짜를 선택해 주세요.")

        if editing:
            submit_column, cancel_column = st.columns(2)
        else:
            submit_column = st.container()
        submit_column.form_submit_button(
            "변경사항 저장" if editing else "할 일 추가", type="primary",
            on_click=submit_task, args=(prefix, task_id),
        )
        if editing:
            cancel_column.form_submit_button("취소", on_click=set_editing_task, args=(None,))


def show_task(task, tag_options):
    status = "done" if task.completed else "open"
    with st.container(key=f"task-{status}-{task.id}", border=True):
        if st.session_state["editing_task"] == task.id:
            show_task_form(tag_options, task)
            return

        title_column, edit_column, delete_column = st.columns([6, 1.55, 1.55], gap="small")
        checkbox_key = f"done_{task.id}"
        st.session_state[checkbox_key] = task.completed
        title_column.checkbox(
            task.title.translate(MARKDOWN_ESCAPES), key=checkbox_key,
            on_change=toggle_task, args=(task.id,),
        )
        edit_column.button("수정", key=f"edit_button_{task.id}", width="stretch",
                           on_click=set_editing_task, args=(task.id,))
        delete_column.button("삭제", key=f"delete_button_{task.id}", width="stretch",
                             on_click=delete_task, args=(task.id,))

        priority_style = ("", "task-label--important", "task-label--urgent")[PRIORITIES.index(task.priority)]
        labels = [f'<span class="task-label {priority_style}">{task.priority}</span>']
        labels.extend(f'<span class="task-label">#{escape(tag)}</span>' for tag in task.tags)
        st.html(f'<div class="task-labels">{"".join(labels)}</div>')


def show_task_list(label, day, tasks_by_day, tag_options, key):
    with st.container(key=f"task-list-{key}", border=True):
        st.subheader(label)
        st.caption(date_label(day))
        daily_tasks = tasks_by_day.get(day, ())
        if not daily_tasks:
            st.caption("등록된 할 일이 없습니다.")
        for task in daily_tasks:
            show_task(task, tag_options)


def show_calendar(today, selected_day, tasks_by_day):
    st.subheader("달력")
    month = st.session_state["calendar_month"]
    with st.container(key="calendar-nav"):
        prev, heading, next_month = st.columns([1, 2, 1], vertical_alignment="center")
        prev.button("← 이전 달", key="previous_month", width="stretch",
                    on_click=change_calendar_month, args=(-1,), disabled=month <= MIN_DATE)
        heading.html(f'<p class="calendar-month">{month.year}년 {month.month}월</p>')
        next_month.button("다음 달 →", key="next_month", width="stretch",
                          on_click=change_calendar_month, args=(1,),
                          disabled=month >= MAX_DATE.replace(day=1))

    with st.container(key="calendar-grid", border=True):
        for column, weekday in zip(st.columns(7, gap="small"), WEEKDAYS):
            column.html(f'<div class="calendar-weekday">{weekday}</div>')
        for week in calendar.Calendar().monthdayscalendar(month.year, month.month):
            for column, day_number in zip(st.columns(7, gap="small"), week):
                if not day_number:
                    continue
                day = month.replace(day=day_number)
                tasks = tasks_by_day.get(day, ())
                help_text = f"{date_label(day)} · {len(tasks)}개 중 {sum(task.completed for task in tasks)}개 완료"
                column.button(
                    str(day_number), key="calendar-today" if day == today else f"calendar-{day.isoformat()}",
                    width="stretch", type="primary" if day == selected_day else "secondary",
                    on_click=select_day, args=(day,), help=help_text,
                )


def main():
    st.set_page_config(page_title="To-do List", layout="wide")
    st.html(APP_STYLES)
    st.title("✨✨✨ To-do List ✨✨✨", text_alignment="center")

    st.subheader("", divider="orange")
    
    today = datetime.now(KST).date()
    tomorrow = today + timedelta(days=1)
    if "selected_day" not in st.session_state:
        select_day(today)

    try:
        with storage_lock():
            st.session_state["tasks"] = load_tasks()
    except STORAGE_ERRORS as error:
        st.error(f"{CSV_PATH.name}을 불러오지 못했습니다. {error}")
        st.stop()

    tasks = st.session_state["tasks"].values()
    error = st.session_state.pop("save_error", None)
    if error:
        st.error(f"할 일을 저장하지 못했습니다. {error}")

    date_column, today_column = st.columns([2, 1], vertical_alignment="bottom")
    date_column.date_input(
        "조회 날짜", value=None, min_value=MIN_DATE, max_value=MAX_DATE,
        format="YYYY-MM-DD", key="date_picker", on_change=use_date_picker,
    )
    today_column.button("오늘로 이동", key="go_today", on_click=select_day, args=(today,))

    selected_day = st.session_state["selected_day"]
    tasks_by_day = {}
    tag_options = dict.fromkeys(DEFAULT_TAGS)
    for task in tasks:
        tasks_by_day.setdefault(task.day, []).append(task)
        tag_options.update(dict.fromkeys(task.tags))
    tag_options = list(tag_options)

    show_task_form(tag_options)
    if selected_day not in (today, tomorrow):
        show_task_list("선택한 날짜", selected_day, tasks_by_day, tag_options, "active")

    today_list, tomorrow_list = st.columns(2)
    with today_list:
        show_task_list("오늘", today, tasks_by_day, tag_options,
                       "active" if selected_day == today else "today")
    with tomorrow_list:
        show_task_list("내일", tomorrow, tasks_by_day, tag_options,
                       "active" if selected_day == tomorrow else "tomorrow")

    show_completion(tasks, today)
    st.divider()
    show_calendar(today, selected_day, tasks_by_day)


if __name__ == "__main__":
    main()
