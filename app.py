import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, time, datetime
from typing import Optional

# Backend imports
from backend import (
    # Users
    create_user, get_user, get_all_users, update_user, delete_user,
    # Tables
    create_table, get_table, get_all_tables, get_available_tables, update_table, delete_table,
    TableStatus,
    # Bookings
    create_booking, get_booking, get_all_bookings, get_bookings_by_user, get_bookings_by_table, update_booking, delete_booking,
    BookingStatus,
    # Setup
    # create_tables,  # removed from auto-run
)


class BookingApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Система бронирования столов")
        self.geometry("1100x700")
        self._build_ui()

    def _build_ui(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True)

        # Tabs
        self.users_tab = ttk.Frame(notebook)
        self.tables_tab = ttk.Frame(notebook)
        self.bookings_tab = ttk.Frame(notebook)

        notebook.add(self.users_tab, text="Пользователи")
        notebook.add(self.tables_tab, text="Столы")
        notebook.add(self.bookings_tab, text="Бронирования")

        self._build_users_tab()
        self._build_tables_tab()
        self._build_bookings_tab()

    # =============== Users Tab ===============
    def _build_users_tab(self) -> None:
        form = ttk.LabelFrame(self.users_tab, text="Форма пользователя")
        form.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        self.user_id_var = tk.StringVar()
        self.user_first_name_var = tk.StringVar()
        self.user_last_name_var = tk.StringVar()
        self.user_phone_var = tk.StringVar()
        self.user_email_var = tk.StringVar()

        # Row 1
        ttk.Label(form, text="ID:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.user_id_var, width=12).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="Имя:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.user_first_name_var, width=24).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Фамилия:").grid(row=0, column=4, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.user_last_name_var, width=24).grid(row=0, column=5, padx=5, pady=5)

        # Row 2
        ttk.Label(form, text="Телефон:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.user_phone_var, width=24).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form, text="Email:").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.user_email_var, width=30).grid(row=1, column=3, padx=5, pady=5, columnspan=3, sticky=tk.W)

        # Buttons
        btns = ttk.Frame(form)
        btns.grid(row=2, column=0, columnspan=6, sticky=tk.W, padx=5, pady=8)
        ttk.Button(btns, text="Добавить запись", command=self._user_new).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Создать", command=self._user_create).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Обновить", command=self._user_update).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Удалить", command=self._user_delete).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Найти по ID", command=self._user_get).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Обновить список", command=self._users_refresh).pack(side=tk.LEFT, padx=4)

        # List
        list_box = ttk.LabelFrame(self.users_tab, text="Список пользователей")
        list_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.users_tree = ttk.Treeview(list_box, columns=("user_id","first_name","last_name","phone","email"), show="headings")
        self.users_tree.heading("user_id", text="ID")
        self.users_tree.heading("first_name", text="Имя")
        self.users_tree.heading("last_name", text="Фамилия")
        self.users_tree.heading("phone", text="Телефон")
        self.users_tree.heading("email", text="Email")
        self.users_tree.column("user_id", width=60, anchor=tk.CENTER)
        self.users_tree.pack(fill=tk.BOTH, expand=True)

        self._users_refresh()

    def _user_new(self) -> None:
        self.user_id_var.set("")
        self.user_first_name_var.set("")
        self.user_last_name_var.set("")
        self.user_phone_var.set("")
        self.user_email_var.set("")

    def _users_refresh(self) -> None:
        for i in self.users_tree.get_children():
            self.users_tree.delete(i)
        try:
            users = get_all_users()
            for u in users:
                self.users_tree.insert("", tk.END, values=(u['user_id'], u['first_name'], u['last_name'], u['phone_number'], u['email']))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить пользователей: {e}")

    def _user_create(self) -> None:
        fn = self.user_first_name_var.get().strip()
        ln = self.user_last_name_var.get().strip()
        ph = self.user_phone_var.get().strip()
        em = self.user_email_var.get().strip() or None
        if not (fn and ln and ph):
            messagebox.showwarning("Проверка", "Имя, фамилия и телефон обязательны")
            return
        try:
            new_id = create_user(fn, ln, ph, em)
            messagebox.showinfo("Успех", f"Пользователь создан, ID={new_id}")
            self._users_refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать пользователя: {e}")

    def _user_update(self) -> None:
        uid = self._parse_int(self.user_id_var.get())
        if uid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID пользователя")
            return
        try:
            ok = update_user(uid,
                             first_name=self.user_first_name_var.get().strip() or None,
                             last_name=self.user_last_name_var.get().strip() or None,
                             phone_number=self.user_phone_var.get().strip() or None,
                             email=(self.user_email_var.get().strip() or None))
            if ok:
                messagebox.showinfo("Успех", "Данные пользователя обновлены")
                self._users_refresh()
            else:
                messagebox.showinfo("Нет изменений", "Нечего обновлять или пользователь не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить пользователя: {e}")

    def _user_delete(self) -> None:
        uid = self._parse_int(self.user_id_var.get())
        if uid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID пользователя")
            return
        if not messagebox.askyesno("Подтверждение", f"Удалить пользователя ID={uid}?"):
            return
        try:
            ok = delete_user(uid)
            if ok:
                messagebox.showinfo("Успех", "Пользователь удален")
                self._users_refresh()
            else:
                messagebox.showinfo("Результат", "Пользователь не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить пользователя: {e}")

    def _user_get(self) -> None:
        uid = self._parse_int(self.user_id_var.get())
        if uid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID пользователя")
            return
        try:
            u = get_user(uid)
            if u:
                self.user_first_name_var.set(u['first_name'] or "")
                self.user_last_name_var.set(u['last_name'] or "")
                self.user_phone_var.set(u['phone_number'] or "")
                self.user_email_var.set(u['email'] or "")
            else:
                messagebox.showinfo("Результат", "Пользователь не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить пользователя: {e}")

    # =============== Tables Tab ===============
    def _build_tables_tab(self) -> None:
        form = ttk.LabelFrame(self.tables_tab, text="Форма стола")
        form.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        self.table_id_var = tk.StringVar()
        self.table_number_var = tk.StringVar()
        self.table_seats_var = tk.StringVar()
        self.table_location_var = tk.StringVar()
        self.table_near_window_var = tk.BooleanVar(value=False)
        self.table_smoking_var = tk.BooleanVar(value=False)
        self.table_status_var = tk.StringVar(value=TableStatus.AVAILABLE.value)
        self.table_desc_var = tk.StringVar()

        # Row 1
        ttk.Label(form, text="ID:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.table_id_var, width=12).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="№ стола:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.table_number_var, width=12).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Мест:").grid(row=0, column=4, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.table_seats_var, width=12).grid(row=0, column=5, padx=5, pady=5)

        # Row 2
        ttk.Label(form, text="Расположение:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        location_combo = ttk.Combobox(form, textvariable=self.table_location_var, values=["Основной зал", "Малый зал", "Веранда"], state="readonly", width=30)
        location_combo.grid(row=1, column=1, padx=5, pady=5, columnspan=2, sticky=tk.W)

        ttk.Checkbutton(form, text="Курящий", variable=self.table_smoking_var).grid(row=1, column=3, padx=5, pady=5)
        ttk.Checkbutton(form, text="У окна", variable=self.table_near_window_var).grid(row=1, column=4, padx=5, pady=5)

        ttk.Label(form, text="Статус:").grid(row=1, column=5, sticky=tk.E, padx=5, pady=5)
        status_combo = ttk.Combobox(form, textvariable=self.table_status_var, state="readonly",
                                    values=[TableStatus.AVAILABLE.value, TableStatus.RESERVED.value], width=14)
        status_combo.grid(row=1, column=6, padx=5, pady=5)

        # Row 3
        ttk.Label(form, text="Описание:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.table_desc_var, width=60).grid(row=2, column=1, padx=5, pady=5, columnspan=6, sticky=tk.W)

        # Buttons
        btns = ttk.Frame(form)
        btns.grid(row=3, column=0, columnspan=7, sticky=tk.W, padx=5, pady=8)
        ttk.Button(btns, text="Добавить запись", command=self._table_new).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Создать", command=self._table_create).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Обновить", command=self._table_update).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Удалить", command=self._table_delete).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Найти по ID", command=self._table_get).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Свободные столы", command=self._tables_available).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Обновить список", command=self._tables_refresh).pack(side=tk.LEFT, padx=4)

        # List
        list_box = ttk.LabelFrame(self.tables_tab, text="Список столов")
        list_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.tables_tree = ttk.Treeview(list_box, columns=(
            "table_id","table_number","seats_count","location","smoking","status","description"), show="headings")
        for cid, title, width in [
            ("table_id", "ID", 60),
            ("table_number", "№", 60),
            ("seats_count", "Мест", 70),
            ("location", "Расположение", 200),
            ("smoking", "Курящий", 70),
            ("status", "Статус", 90),
            ("description", "Описание", 250),
        ]:
            self.tables_tree.heading(cid, text=title)
            self.tables_tree.column(cid, width=width, anchor=tk.W)
        self.tables_tree.pack(fill=tk.BOTH, expand=True)

        self._tables_refresh()

    def _table_new(self) -> None:
        self.table_id_var.set("")
        self.table_number_var.set("")
        self.table_seats_var.set("")
        self.table_location_var.set("")
        self.table_near_window_var.set(False)
        self.table_smoking_var.set(False)
        self.table_status_var.set(TableStatus.AVAILABLE.value)
        self.table_desc_var.set("")

    def _tables_refresh(self) -> None:
        for i in self.tables_tree.get_children():
            self.tables_tree.delete(i)
        try:
            rows = get_all_tables()
            for t in rows:
                self.tables_tree.insert("", tk.END, values=(
                    t['table_id'], t['table_number'], t['seats_count'], t['location'],
                    'Да' if t['is_smoking_allowed'] else 'Нет', t['status'], t['description']
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить столы: {e}")

    def _tables_available(self) -> None:
        guests_str = tk.simpledialog.askstring("Доступные столы", "Введите количество гостей (необязательно):")
        guests = None
        if guests_str:
            guests = self._parse_int(guests_str)
        try:
            rows = get_available_tables(guests) if guests else get_available_tables()
            for i in self.tables_tree.get_children():
                self.tables_tree.delete(i)
            for t in rows:
                self.tables_tree.insert("", tk.END, values=(
                    t['table_id'], t['table_number'], t['seats_count'], t['location'],
                    'Да' if t['is_smoking_allowed'] else 'Нет', t['status'], t['description']
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить доступные столы: {e}")

    def _table_create(self) -> None:
        try:
            number = self._require_int(self.table_number_var.get(), "№ стола")
            seats = self._require_int(self.table_seats_var.get(), "Количество мест")
            location = self._require_nonempty(self.table_location_var.get(), "Расположение")
            is_smoking = bool(self.table_smoking_var.get())
            status = TableStatus(self.table_status_var.get())
            # Включаем признак "У окна" в описание, если задан
            desc_base = self.table_desc_var.get().strip()
            near_window_text = f"; У окна: {'Да' if self.table_near_window_var.get() else 'Нет'}"
            desc = (desc_base + near_window_text).strip("; ") if desc_base else near_window_text.replace("; ", "")
            new_id = create_table(number, seats, location, is_smoking, status, desc)
            messagebox.showinfo("Успех", f"Стол создан, ID={new_id}")
            self._tables_refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать стол: {e}")

    def _table_update(self) -> None:
        tid = self._parse_int(self.table_id_var.get())
        if tid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID стола")
            return
        try:
            desc_base = self.table_desc_var.get().strip() or None
            if desc_base is not None:
                near_window_text = f"; У окна: {'Да' if self.table_near_window_var.get() else 'Нет'}"
                desc_base = (desc_base + near_window_text).strip("; ")
            ok = update_table(
                tid,
                table_number=self._optional_int(self.table_number_var.get()),
                seats_count=self._optional_int(self.table_seats_var.get()),
                location=(self.table_location_var.get().strip() or None),
                is_smoking_allowed=self.table_smoking_var.get(),
                status=TableStatus(self.table_status_var.get()) if self.table_status_var.get() else None,
                description=desc_base,
            )
            if ok:
                messagebox.showinfo("Успех", "Данные стола обновлены")
                self._tables_refresh()
            else:
                messagebox.showinfo("Нет изменений", "Нечего обновлять или стол не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить стол: {e}")

    def _table_delete(self) -> None:
        tid = self._parse_int(self.table_id_var.get())
        if tid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID стола")
            return
        if not messagebox.askyesno("Подтверждение", f"Удалить стол ID={tid}?"):
            return
        try:
            ok = delete_table(tid)
            if ok:
                messagebox.showinfo("Успех", "Стол удален")
                self._tables_refresh()
            else:
                messagebox.showinfo("Результат", "Стол не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить стол: {e}")

    def _table_get(self) -> None:
        tid = self._parse_int(self.table_id_var.get())
        if tid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID стола")
        else:
            try:
                t = get_table(tid)
                if t:
                    self.table_number_var.set(t['table_number'])
                    self.table_seats_var.set(t['seats_count'])
                    self.table_location_var.set(t['location'])
                    self.table_smoking_var.set(bool(t['is_smoking_allowed']))
                    self.table_status_var.set(t['status'])
                    self.table_desc_var.set(t['description'] or "")
                else:
                    messagebox.showinfo("Результат", "Стол не найден")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось получить стол: {e}")

    # =============== Bookings Tab ===============
    def _build_bookings_tab(self) -> None:
        form = ttk.LabelFrame(self.bookings_tab, text="Форма бронирования")
        form.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        self.booking_id_var = tk.StringVar()
        self.booking_user_id_var = tk.StringVar()
        self.booking_table_id_var = tk.StringVar()
        self.booking_date_var = tk.StringVar()
        self.booking_time_var = tk.StringVar()
        self.booking_guests_var = tk.StringVar()
        self.booking_status_var = tk.StringVar(value=BookingStatus.PENDING.value)
        self.booking_requests_var = tk.StringVar()
        self.booking_duration_var = tk.StringVar(value="2")
        self.booking_user_name_var = tk.StringVar()

        # Row 1
        ttk.Label(form, text="ID:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_id_var, width=10).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form, text="User ID:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_user_id_var, width=10).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(form, text="Имя:").grid(row=0, column=4, sticky=tk.W, padx=5, pady=5)
        name_entry = ttk.Entry(form, textvariable=self.booking_user_name_var, width=28, state='readonly')
        name_entry.grid(row=0, column=5, padx=5, pady=5)
        ttk.Button(form, text="Найти имя", command=self._booking_fill_user_name).grid(row=0, column=6, padx=5, pady=5)

        ttk.Label(form, text="Table ID:").grid(row=0, column=7, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_table_id_var, width=10).grid(row=0, column=8, padx=5, pady=5)

        # Row 2
        ttk.Label(form, text="Дата (DD-MM-YYYY):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_date_var, width=14).grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(form, text="Время (HH:MM):").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_time_var, width=10).grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(form, text="Гостей:").grid(row=1, column=4, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_guests_var, width=10).grid(row=1, column=5, padx=5, pady=5)

        # Row 3
        ttk.Label(form, text="Статус:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Combobox(form, textvariable=self.booking_status_var, state="readonly",
                     values=[BookingStatus.PENDING.value, BookingStatus.CONFIRMED.value, BookingStatus.CANCELLED.value, BookingStatus.COMPLETED.value],
                     width=16).grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(form, text="Пожелания:").grid(row=2, column=2, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_requests_var, width=40).grid(row=2, column=3, columnspan=2, padx=5, pady=5, sticky=tk.W)

        ttk.Label(form, text="Длительность (ч.):").grid(row=2, column=5, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(form, textvariable=self.booking_duration_var, width=6).grid(row=2, column=6, padx=5, pady=5)

        # Buttons
        btns = ttk.Frame(form)
        btns.grid(row=3, column=0, columnspan=7, sticky=tk.W, padx=5, pady=8)
        ttk.Button(btns, text="Добавить запись", command=self._booking_new).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Проверить доступность", command=self._booking_check_availability).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Создать", command=self._booking_create).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Обновить", command=self._booking_update).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Удалить", command=self._booking_delete).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Найти по ID", command=self._booking_get).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="По пользователю", command=self._bookings_by_user).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="По столу", command=self._bookings_by_table).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Все", command=self._bookings_refresh).pack(side=tk.LEFT, padx=4)

        # List
        list_box = ttk.LabelFrame(self.bookings_tab, text="Список бронирований")
        list_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.bookings_tree = ttk.Treeview(list_box, columns=(
            "booking_id","user_id","table_id","booking_date","booking_time","guests_count","status","duration_hours","special_requests"
        ), show="headings")
        headings = [
            ("booking_id","ID",60),("user_id","User",70),("table_id","Table",70),
            ("booking_date","Дата",100),("booking_time","Время",90),("guests_count","Гостей",70),
            ("status","Статус",100),("duration_hours","Часы",60),("special_requests","Пожелания",250)
        ]
        for cid, title, width in headings:
            self.bookings_tree.heading(cid, text=title)
            self.bookings_tree.column(cid, width=width, anchor=tk.W)
        self.bookings_tree.pack(fill=tk.BOTH, expand=True)

        self._bookings_refresh()
        # Авто-заполнение имени при изменении User ID
        self.booking_user_id_var.trace_add('write', lambda *args: self._booking_fill_user_name(silent=True))

    def _booking_new(self) -> None:
        self.booking_id_var.set("")
        self.booking_user_id_var.set("")
        self.booking_table_id_var.set("")
        self.booking_date_var.set("")
        self.booking_time_var.set("")
        self.booking_guests_var.set("")
        self.booking_status_var.set(BookingStatus.PENDING.value)
        self.booking_requests_var.set("")
        self.booking_duration_var.set("2")
        self.booking_user_name_var.set("")

    def _bookings_refresh(self) -> None:
        self._bookings_fill(get_all_bookings())

    def _bookings_fill(self, rows) -> None:
        for i in self.bookings_tree.get_children():
            self.bookings_tree.delete(i)
        try:
            for b in rows:
                self.bookings_tree.insert("", tk.END, values=(
                    b['booking_id'], b['user_id'], b['table_id'],
                    self._format_date(b['booking_date']), str(b['booking_time']), b['guests_count'],
                    b['status'], b['duration_hours'], b['special_requests']
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить бронирования: {e}")

    def _bookings_by_user(self) -> None:
        uid = self._parse_int(self.booking_user_id_var.get())
        if uid is None:
            messagebox.showwarning("Проверка", "Укажите корректный User ID")
            return
        self._bookings_fill(get_bookings_by_user(uid))

    def _bookings_by_table(self) -> None:
        tid = self._parse_int(self.booking_table_id_var.get())
        if tid is None:
            messagebox.showwarning("Проверка", "Укажите корректный Table ID")
            return
        self._bookings_fill(get_bookings_by_table(tid))

    def _booking_check_availability(self) -> None:
        try:
            tid = self._require_int(self.booking_table_id_var.get(), "Table ID")
            bdate = self._require_date(self.booking_date_var.get(), "Дата")
            btime = self._require_time(self.booking_time_var.get(), "Время")
            duration = self._optional_int(self.booking_duration_var.get()) or 2
            # Проверяем пересечения по времени для указанной даты и стола
            conflicts = []
            for b in get_bookings_by_table(tid):
                if self._format_date(b['booking_date']) != self._format_date(bdate):
                    continue
                if self._times_overlap(btime, duration, b['booking_time'], b['duration_hours']):
                    conflicts.append(b)
            if conflicts:
                messagebox.showwarning("Недоступно", "Выбранное время занято для этого стола")
            else:
                messagebox.showinfo("Доступно", "Стол свободен на указанное время")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось проверить доступность: {e}")

    def _times_overlap(self, start1: time, dur1: int, start2: time, dur2: int) -> bool:
        today = date.today()
        s1 = datetime.combine(today, start1)
        e1 = s1.replace(hour=s1.hour + dur1)
        s2 = datetime.combine(today, start2)
        e2 = s2.replace(hour=s2.hour + dur2)
        return max(s1, s2) < min(e1, e2)

    def _booking_create(self) -> None:
        try:
            uid = self._require_int(self.booking_user_id_var.get(), "User ID")
            tid = self._require_int(self.booking_table_id_var.get(), "Table ID")
            bdate = self._require_date(self.booking_date_var.get(), "Дата")
            btime = self._require_time(self.booking_time_var.get(), "Время")
            guests = self._require_int(self.booking_guests_var.get(), "Гостей")
            status = BookingStatus(self.booking_status_var.get())
            requests = self.booking_requests_var.get().strip() or None
            duration = self._optional_int(self.booking_duration_var.get()) or 2
            new_id = create_booking(uid, tid, bdate, btime, guests, status, requests, duration)
            messagebox.showinfo("Успех", f"Бронирование создано, ID={new_id}")
            # Добавляем только что созданную запись в конец списка без полной перезагрузки
            try:
                b = get_booking(new_id)
                if b:
                    self.bookings_tree.insert("", tk.END, values=(
                        b['booking_id'], b['user_id'], b['table_id'],
                        self._format_date(b['booking_date']), str(b['booking_time']), b['guests_count'],
                        b['status'], b['duration_hours'], b['special_requests']
                    ))
            except Exception:
                # если не удалось получить — обновим полностью
                self._bookings_refresh()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать бронирование: {e}")

    def _booking_update(self) -> None:
        bid = self._parse_int(self.booking_id_var.get())
        if bid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID бронирования")
            return
        try:
            ok = update_booking(
                bid,
                user_id=self._optional_int(self.booking_user_id_var.get()),
                table_id=self._optional_int(self.booking_table_id_var.get()),
                booking_date=self._optional_date(self.booking_date_var.get()),
                booking_time=self._optional_time(self.booking_time_var.get()),
                guests_count=self._optional_int(self.booking_guests_var.get()),
                status=BookingStatus(self.booking_status_var.get()) if self.booking_status_var.get() else None,
                special_requests=(self.booking_requests_var.get().strip() or None),
                duration_hours=self._optional_int(self.booking_duration_var.get()),
            )
            if ok:
                messagebox.showinfo("Успех", "Бронирование обновлено")
                self._bookings_refresh()
            else:
                messagebox.showinfo("Нет изменений", "Нечего обновлять или запись не найдена")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить бронирование: {e}")

    def _booking_delete(self) -> None:
        bid = self._parse_int(self.booking_id_var.get())
        if bid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID бронирования")
            return
        if not messagebox.askyesno("Подтверждение", f"Удалить бронирование ID={bid}?"):
            return
        try:
            ok = delete_booking(bid)
            if ok:
                messagebox.showinfo("Успех", "Бронирование удалено")
                self._bookings_refresh()
            else:
                messagebox.showinfo("Результат", "Запись не найдена")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить бронирование: {e}")

    def _booking_get(self) -> None:
        bid = self._parse_int(self.booking_id_var.get())
        if bid is None:
            messagebox.showwarning("Проверка", "Укажите корректный ID бронирования")
            return
        try:
            b = get_booking(bid)
            if b:
                self.booking_user_id_var.set(b['user_id'])
                self.booking_table_id_var.set(b['table_id'])
                self.booking_date_var.set(self._format_date(b['booking_date']))
                self.booking_time_var.set(str(b['booking_time']))
                self.booking_guests_var.set(b['guests_count'])
                self.booking_status_var.set(b['status'])
                self.booking_requests_var.set(b['special_requests'] or "")
                self.booking_duration_var.set(b['duration_hours'])
                self._booking_fill_user_name(silent=True)
            else:
                messagebox.showinfo("Результат", "Бронирование не найдено")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить бронирование: {e}")

    def _booking_fill_user_name(self, silent: bool = False) -> None:
        uid = self._parse_int(self.booking_user_id_var.get())
        if uid is None:
            self.booking_user_name_var.set("")
            if not silent:
                messagebox.showwarning("Проверка", "Укажите корректный User ID")
            return
        try:
            user = get_user(uid)
            if user:
                full_name = f"{user['first_name']} {user['last_name']}".strip()
                self.booking_user_name_var.set(full_name)
            else:
                self.booking_user_name_var.set("")
                if not silent:
                    messagebox.showinfo("Результат", "Пользователь не найден")
        except Exception as e:
            if not silent:
                messagebox.showerror("Ошибка", f"Не удалось получить пользователя: {e}")

    # =============== Helpers ===============
    def _parse_int(self, s: str) -> Optional[int]:
        try:
            return int(str(s).strip())
        except Exception:
            return None

    def _optional_int(self, s: str) -> Optional[int]:
        s = (s or "").strip()
        return int(s) if s else None

    def _require_int(self, s: str, field: str) -> int:
        v = self._parse_int(s)
        if v is None:
            raise ValueError(f"Поле '{field}' должно быть целым числом")
        return v

    def _require_nonempty(self, s: str, field: str) -> str:
        s = (s or "").strip()
        if not s:
            raise ValueError(f"Поле '{field}' обязательно")
        return s

    def _require_date(self, s: str, field: str) -> date:
        try:
            return datetime.strptime(s.strip(), "%d-%m-%Y").date()
        except Exception:
            raise ValueError(f"Поле '{field}' должно быть в формате DD-MM-YYYY")

    def _require_time(self, s: str, field: str) -> time:
        try:
            parts = s.strip().split(":")
            return time(hour=int(parts[0]), minute=int(parts[1]))
        except Exception:
            raise ValueError(f"Поле '{field}' должно быть в формате HH:MM")

    def _optional_date(self, s: str) -> Optional[date]:
        s = (s or "").strip()
        if not s:
            return None
        return datetime.strptime(s, "%d-%m-%Y").date()

    def _optional_time(self, s: str) -> Optional[time]:
        s = (s or "").strip()
        if not s:
            return None
        parts = s.split(":")
        return time(hour=int(parts[0]), minute=int(parts[1]))

    def _format_date(self, d) -> str:
        try:
            if isinstance(d, date):
                return d.strftime("%d-%m-%Y")
            # ISO string fallback
            return datetime.fromisoformat(str(d)).strftime("%d-%m-%Y")
        except Exception:
            return str(d)


def main() -> None:
    # Do NOT recreate tables automatically on GUI start to preserve data
    app = BookingApp()
    app.mainloop()


if __name__ == "__main__":
    main()
