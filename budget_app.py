import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import bcrypt
import json
import os
from PIL import Image, ImageTk
import matplotlib
matplotlib.use('Agg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

USERS_FILE = 'users.json'
DATA_FILE = 'data.json'

# Helper functions for file storage

def load_json(filename, default):
    if not os.path.exists(filename):
        return default
    with open(filename, 'r') as f:
        try:
            return json.load(f)
        except Exception:
            return default

def save_json(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

# Authentication logic
class AuthWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.title('Login / Register')
        self.on_success = on_success
        self.geometry('800x600')
        self.resizable(False, False)
        # Set background image
        try:
            bg_img = Image.open('background.png')
            win_w, win_h = 800, 600
            img_w, img_h = bg_img.size
            aspect = img_w / img_h
            target_aspect = win_w / win_h
            if aspect > target_aspect:
                new_h = win_h
                new_w = int(aspect * new_h)
            else:
                new_w = win_w
                new_h = int(new_w / aspect)
            bg_img = bg_img.resize((new_w, new_h), Image.LANCZOS)
            left = (new_w - win_w) // 2
            top = (new_h - win_h) // 2
            bg_img = bg_img.crop((left, top, left + win_w, top + win_h))
            self.bg_photo = ImageTk.PhotoImage(bg_img)
            bg_label = tk.Label(self, image=self.bg_photo)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception:
            self.configure(bg='#f5f6fa')
        # Overlay frame for login/register form
        overlay = tk.Frame(self, bg='#ffffff', bd=0, highlightthickness=0)
        overlay.place(relx=0.5, rely=0.5, anchor='center', width=400, height=400)
        # Heading
        tk.Label(overlay, text='Budget Wisely, Live Better', font=('Segoe UI', 18, 'bold'), bg='#ffffff', fg='#273c75').pack(pady=(30, 10))
        tk.Label(overlay, text='Welcome to Budget Tracker', font=('Segoe UI', 12, 'bold'), bg='#ffffff', fg='#353b48').pack(pady=(0, 10))
        form_frame = tk.Frame(overlay, bg='#ffffff')
        form_frame.pack(pady=5)
        tk.Label(form_frame, text='Username:', font=('Segoe UI', 10), bg='#ffffff').grid(row=0, column=0, sticky='e', padx=5, pady=5)
        self.username_entry = tk.Entry(form_frame, font=('Segoe UI', 10))
        self.username_entry.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(form_frame, text='Password:', font=('Segoe UI', 10), bg='#ffffff').grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.password_entry = tk.Entry(form_frame, show='*', font=('Segoe UI', 10))
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)
        btn_frame = tk.Frame(overlay, bg='#ffffff')
        btn_frame.pack(pady=10)
        self.login_btn = tk.Button(btn_frame, text='Login', command=self.login, font=('Segoe UI', 10, 'bold'), bg='#00a8ff', fg='white', relief='flat', activebackground='#0097e6', width=10)
        self.login_btn.grid(row=0, column=0, padx=5)
        self.register_btn = tk.Button(btn_frame, text='Register', command=self.register, font=('Segoe UI', 10, 'bold'), bg='#44bd32', fg='white', relief='flat', activebackground='#4cd137', width=10)
        self.register_btn.grid(row=0, column=1, padx=5)
        self.status = tk.Label(overlay, text='', fg='red', bg='#ffffff', font=('Segoe UI', 10))
        self.status.pack(pady=5)

    def login(self):
        users = load_json(USERS_FILE, {})
        username = self.username_entry.get().strip()
        password = self.password_entry.get().encode()
        if username in users:
            hashed = users[username]['password'].encode()
            if bcrypt.checkpw(password, hashed):
                self.on_success(username)
                self.destroy()
                return
        self.status.config(text='Invalid credentials')

    def register(self):
        users = load_json(USERS_FILE, {})
        username = self.username_entry.get().strip()
        password = self.password_entry.get().encode()
        if not username or not password:
            self.status.config(text='Enter username and password')
            return
        if username in users:
            self.status.config(text='User already exists')
            return
        hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode()
        users[username] = {'password': hashed}
        save_json(USERS_FILE, users)
        self.status.config(text='Registered! Please login.')

    def on_close(self):
        self.master.destroy()

class BudgetApp(tk.Tk):
    
    def __init__(self):
        super().__init__()
        self.title('Budget Tracker')
        self.geometry('1400x1000')
        self.resizable(True, True)
        self.minsize(1200, 950)
        self.username = None
        self.data = None
        self.auth_window = AuthWindow(self, self.on_login_success)
        self.withdraw()

    def on_login_success(self, username):
        print(f"Login successful for user: {username}")
        self.username = username
        self.data = load_json(DATA_FILE, {})
        if username not in self.data:
            self.data[username] = {'budget': 0, 'expenses': []}
            save_json(DATA_FILE, self.data)
        print("Building UI...")
        self.deiconify()
        self.auth_window = None
        self.build_ui()
        print("UI built successfully")
        # Ensure window is visible and focused
        self.lift()
        self.focus_force()
        print("Window should now be visible and focused")

    def build_ui(self):
        print("Starting build_ui...")
        for widget in self.winfo_children():
            widget.destroy()
        self.configure(bg='#f5f6fa')
        # Top bar: Heading and Logout
        top_frame = tk.Frame(self, bg='#f5f6fa')
        top_frame.pack(fill='x', pady=(18, 0), padx=10)
        tk.Label(top_frame, text='Budget Wisely, Live Better', font=('Segoe UI', 22, 'bold'), bg='#f5f6fa', fg='#273c75').pack(side='left', padx=(30, 0))
        tk.Button(top_frame, text='Logout', command=self.logout, font=('Segoe UI', 10, 'bold'), bg='#e84118', fg='white', relief='flat', activebackground='#c23616').pack(side='right', padx=(0, 10), pady=4)
        # Welcome and Budget
        tk.Label(self, text=f'Welcome, {self.username}', font=('Segoe UI', 14, 'bold'), bg='#f5f6fa', fg='#353b48').pack(pady=(12, 2))
        
        # Summary Cards
        summary_frame = tk.Frame(self, bg='#f5f6fa')
        summary_frame.pack(pady=(10, 15))
        
        # Total Spent Card
        total_spent_frame = tk.Frame(summary_frame, bg='#ffffff', relief='flat', bd=1, highlightthickness=1, highlightbackground='#dcdde1')
        total_spent_frame.pack(side='left', padx=(0, 10), ipadx=15, ipady=10)
        tk.Label(total_spent_frame, text='Total Spent', font=('Segoe UI', 10), bg='#ffffff', fg='#7f8c8d').pack()
        self.total_spent_var = tk.StringVar()
        tk.Label(total_spent_frame, textvariable=self.total_spent_var, font=('Segoe UI', 16, 'bold'), bg='#ffffff', fg='#e74c3c').pack()
        
        # Remaining Budget Card
        remaining_frame = tk.Frame(summary_frame, bg='#ffffff', relief='flat', bd=1, highlightthickness=1, highlightbackground='#dcdde1')
        remaining_frame.pack(side='left', padx=(0, 10), ipadx=15, ipady=10)
        tk.Label(remaining_frame, text='Remaining Budget', font=('Segoe UI', 10), bg='#ffffff', fg='#7f8c8d').pack()
        self.remaining_var = tk.StringVar()
        tk.Label(remaining_frame, textvariable=self.remaining_var, font=('Segoe UI', 16, 'bold'), bg='#ffffff', fg='#27ae60').pack()
        
        # Budget Card
        budget_card_frame = tk.Frame(summary_frame, bg='#ffffff', relief='flat', bd=1, highlightthickness=1, highlightbackground='#dcdde1')
        budget_card_frame.pack(side='left', padx=(0, 10), ipadx=15, ipady=10)
        tk.Label(budget_card_frame, text='Budget', font=('Segoe UI', 10), bg='#ffffff', fg='#7f8c8d').pack()
        self.budget_card_var = tk.StringVar()
        tk.Label(budget_card_frame, textvariable=self.budget_card_var, font=('Segoe UI', 16, 'bold'), bg='#ffffff', fg='#3498db').pack()
        
        # Budget Setting Frame
        budget_frame = tk.Frame(self, bg='#f5f6fa')
        budget_frame.pack(pady=(0, 18))
        
        # Budget Target Section
        budget_target_frame = tk.Frame(budget_frame, bg='#f5f6fa')
        budget_target_frame.pack(side='left', padx=(0, 20))
        tk.Label(budget_target_frame, text='Budget Target:', font=('Segoe UI', 11), bg='#f5f6fa').pack(side='left', padx=5)
        self.budget_var = tk.StringVar(value=str(self.data[self.username]['budget']))
        self.budget_entry = tk.Entry(budget_target_frame, textvariable=self.budget_var, width=12, font=('Segoe UI', 11))
        self.budget_entry.pack(side='left', padx=5)
        tk.Button(budget_target_frame, text='Set', command=self.set_budget, font=('Segoe UI', 10, 'bold'), bg='#00a8ff', fg='white', relief='flat', activebackground='#0097e6').pack(side='left', padx=5)
        
        # Add Budget Section
        add_budget_frame = tk.Frame(budget_frame, bg='#f5f6fa')
        add_budget_frame.pack(side='left', padx=(0, 20))
        tk.Label(add_budget_frame, text='Add Budget:', font=('Segoe UI', 11), bg='#f5f6fa').pack(side='left', padx=5)
        self.add_budget_var = tk.StringVar()
        self.add_budget_entry = tk.Entry(add_budget_frame, textvariable=self.add_budget_var, width=12, font=('Segoe UI', 11))
        self.add_budget_entry.pack(side='left', padx=5)
        tk.Button(add_budget_frame, text='Add', command=self.add_budget, font=('Segoe UI', 10, 'bold'), bg='#44bd32', fg='white', relief='flat', activebackground='#4cd137').pack(side='left', padx=5)
        # Middle: Table and Pie Chart
        middle_frame = tk.Frame(self, bg='#f5f6fa')
        middle_frame.pack(fill='both', expand=True, padx=18, pady=(0, 10))
        # Limit the height of middle frame to leave space for bottom section
        middle_frame.pack_propagate(False)
        middle_frame.configure(height=300)
        left_frame = tk.Frame(middle_frame, bg='#f5f6fa')
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 16), pady=10)
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview.Heading', font=('Segoe UI', 11, 'bold'), background='#00a8ff', foreground='white')
        style.configure('Treeview', font=('Segoe UI', 10), rowheight=28, background='#f5f6fa', fieldbackground='#f5f6fa')
        tree_frame = tk.Frame(left_frame, bg='#f5f6fa')
        tree_frame.pack(fill='both', expand=True)
        self.tree = ttk.Treeview(tree_frame, columns=('Amount', 'Category', 'Note', 'Actions'), show='headings', selectmode='browse')
        self.tree.heading('Amount', text='Amount')
        self.tree.heading('Category', text='Category')
        self.tree.heading('Note', text='Note')
        self.tree.heading('Actions', text='Actions')
        self.tree.column('Amount', anchor='center', width=100, stretch=True)
        self.tree.column('Category', anchor='center', width=120, stretch=True)
        self.tree.column('Note', anchor='center', width=150, stretch=True)
        self.tree.column('Actions', anchor='center', width=140, minwidth=140, stretch=False)
        self.tree.pack(fill='both', expand=True)
        
        # Bind events for treeview
        self.tree.bind('<Configure>', self.on_tree_configure)
        self.tree.bind('<ButtonRelease-1>', self.on_tree_click)
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        self.tree.bind('<MouseWheel>', self.on_tree_scroll)
        
        # Bind window resize event
        self.bind('<Configure>', self.on_window_resize)
        
        self.refresh_expenses()
        # Ensure action buttons are created after initial load
        self.after(100, self.refresh_action_buttons)
        self.right_frame = tk.Frame(middle_frame, bg='#f5f6fa')
        self.right_frame.pack(side='left', fill='both', expand=True, padx=(10, 0), pady=10)
        self.pie_canvas = None
        self.draw_pie_chart(self.right_frame)
        
        # Add Expense Section - Visual Separator
        separator_frame = tk.Frame(self, bg='#dcdde1', height=3)
        separator_frame.pack(fill='x', pady=(20, 10), padx=18)
        

        # Bottom: Entry fields and buttons in a single grid row
        bottom_frame = tk.Frame(self, bg='#ffffff', relief='flat', bd=1, highlightthickness=1, highlightbackground='#dcdde1')
        bottom_frame.pack(fill='x', pady=(0, 20), padx=18)
        bottom_row = tk.Frame(bottom_frame, bg='#ffffff')
        bottom_row.pack(fill='x', pady=15, padx=15)
        
        # Left side - Input fields
        input_frame = tk.Frame(bottom_row, bg='#ffffff')
        input_frame.pack(side='left', fill='x', expand=True)
        
        tk.Label(input_frame, text='Amount:', font=('Segoe UI', 10), bg='#ffffff').grid(row=0, column=0, padx=(10, 2), pady=2, sticky='w')
        self.amount_var = tk.StringVar()
        tk.Entry(input_frame, textvariable=self.amount_var, width=10, font=('Segoe UI', 10)).grid(row=0, column=1, padx=2, pady=2, sticky='w')
        tk.Label(input_frame, text='Category:', font=('Segoe UI', 10), bg='#ffffff').grid(row=0, column=2, padx=2, pady=2, sticky='w')
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, values=['Food', 'Transport', 'Bills', 'Shopping', 'Other'], width=12, font=('Segoe UI', 10))
        self.category_combo.grid(row=0, column=3, padx=2, pady=2, sticky='w')
        tk.Label(input_frame, text='Note:', font=('Segoe UI', 10), bg='#ffffff').grid(row=0, column=4, padx=(20, 2), pady=2, sticky='w')
        self.note_var = tk.StringVar()
        tk.Entry(input_frame, textvariable=self.note_var, width=18, font=('Segoe UI', 10)).grid(row=0, column=5, padx=2, pady=2, sticky='w')
        
        # Right side - Action buttons
        button_frame = tk.Frame(bottom_row, bg='#ffffff')
        button_frame.pack(side='right', padx=(20, 0))
        
        # Make buttons more prominent and ensure visibility with proper widths
        add_btn = tk.Button(button_frame, text='➕ ADD', command=self.add_expense, 
                           font=('Segoe UI', 11, 'bold'), bg='#44bd32', fg='white', 
                           relief='raised', bd=2, activebackground='#4cd137', width=12, height=2)
        add_btn.pack(side='left', padx=4, pady=5)
        
        edit_btn = tk.Button(button_frame, text='✏️ EDIT', command=self.edit_expense, 
                            font=('Segoe UI', 11, 'bold'), bg='#fbc531', fg='black', 
                            relief='raised', bd=2, activebackground='#e1b12c', width=12, height=2)
        edit_btn.pack(side='left', padx=4, pady=5)
        
        delete_btn = tk.Button(button_frame, text='🗑️ DELETE', command=self.delete_expense, 
                              font=('Segoe UI', 11, 'bold'), bg='#e84118', fg='white', 
                              relief='raised', bd=2, activebackground='#c23616', width=12, height=2)
        delete_btn.pack(side='left', padx=4, pady=5)
        
        # Smart Tips Section
        self.create_smart_tips_section()
        
        # Summary text at the very bottom
        self.summary_var = tk.StringVar()
        summary_label = tk.Label(self, textvariable=self.summary_var, font=('Segoe UI', 12, 'bold'), bg='#f5f6fa', fg='#353b48')
        summary_label.pack(pady=(15, 10))
        self.update_summary()

    def get_remaining_budget(self):
        user_data = self.data[self.username]
        budget = user_data.get('budget', 0)
        total = sum(exp['amount'] for exp in user_data['expenses'])
        return round(budget - total, 2)

    def get_budget_percentage(self):
        """Calculate the percentage of budget spent"""
        user_data = self.data[self.username]
        budget = user_data.get('budget', 0)
        if budget == 0:
            return 0
        total = sum(exp['amount'] for exp in user_data['expenses'])
        return min((total / budget) * 100, 100)

    def get_smart_tip(self):
        """Get smart tip based on budget percentage"""
        percentage = self.get_budget_percentage()
        
        if percentage <= 10:
            return "Just getting started — plenty of budget left. Keep things steady."
        elif percentage <= 20:
            return "Off to a good start. No stress, but maybe hold back on impulse buys."
        elif percentage <= 30:
            return "You're doing fine. This is a good point to glance over what you've spent so far."
        elif percentage <= 40:
            return "Almost halfway. Ask yourself if anything you're spending on can wait."
        elif percentage <= 50:
            return "Half your budget's gone — not bad, but now's a smart time to slow it down."
        elif percentage <= 60:
            return "You're getting into the heavier zone. Try to stick to essentials."
        elif percentage <= 70:
            return "Budget's getting tight. Think twice before spending on anything extra."
        elif percentage <= 80:
            return "Careful now. It's probably a good idea to stop and reassess things."
        elif percentage <= 90:
            return "You're nearly maxed out. Only spend if it's absolutely necessary."
        else:
            return "You've exceeded your budget! Time to review your spending habits."

    def create_smart_tips_section(self):
        """Create the smart tips section"""
        # Smart Tips Container
        tips_frame = tk.Frame(self, bg='#2c3e50', relief='flat', bd=1, highlightthickness=1, highlightbackground='#34495e')
        tips_frame.pack(fill='x', padx=18, pady=(0, 15))
        
        # Header
        header_frame = tk.Frame(tips_frame, bg='#2c3e50')
        header_frame.pack(fill='x', pady=(15, 10))
        tk.Label(header_frame, text='Smart Tips', font=('Segoe UI', 16, 'bold'), 
                bg='#2c3e50', fg='white').pack()
        
        # Tips content frame
        content_frame = tk.Frame(tips_frame, bg='#2c3e50')
        content_frame.pack(fill='x', padx=20, pady=(0, 15))
        
        # Current tip display
        self.tip_var = tk.StringVar()
        tip_label = tk.Label(content_frame, textvariable=self.tip_var, font=('Segoe UI', 12), 
                           bg='#2c3e50', fg='white', wraplength=600, justify='left')
        tip_label.pack(pady=5)
        
        # Budget percentage display
        self.percentage_var = tk.StringVar()
        percentage_label = tk.Label(content_frame, textvariable=self.percentage_var, 
                                  font=('Segoe UI', 14, 'bold'), bg='#2c3e50', fg='#f39c12')
        percentage_label.pack(pady=5)
        
        # Update the tip initially
        self.update_smart_tip()

    def update_smart_tip(self):
        """Update the smart tip display"""
        percentage = self.get_budget_percentage()
        tip = self.get_smart_tip()
        
        if hasattr(self, 'tip_var'):
            self.tip_var.set(tip)
        if hasattr(self, 'percentage_var'):
            self.percentage_var.set(f"You're spending {percentage:.1f}% of your budget!")

    def create_row_actions(self, item, row_index):
        """Create action buttons for each row in the treeview"""
        # Schedule the button creation after the treeview is fully rendered
        self.after(10, lambda: self._create_buttons_after_render(item, row_index))

    def _create_buttons_after_render(self, item, row_index):
        """Create buttons after the treeview is rendered"""
        try:
            # Get the bounding box of the Actions column for this item
            bbox = self.tree.bbox(item, 'Actions')
            if bbox:
                x, y, width, height = bbox
                
                # Ensure minimum width for the button frame
                min_width = 120  # Minimum width to accommodate both buttons
                if width < min_width:
                    width = min_width
                
                # Create a frame for the buttons
                button_frame = tk.Frame(self.tree, bg='#f5f6fa', relief='flat', bd=0)
                button_frame.place(x=x+2, y=y+1, width=width-4, height=height-2)
                
                # Edit button
                edit_btn = tk.Button(button_frame, text='Edit', command=lambda idx=row_index: self.edit_row_expense(idx),
                                   font=('Segoe UI', 8, 'bold'), bg='#fbc531', fg='black', 
                                   relief='flat', activebackground='#e1b12c', width=8, height=1)
                edit_btn.pack(side='left', padx=2, fill='both', expand=True)
                
                # Delete button
                delete_btn = tk.Button(button_frame, text='Del', command=lambda idx=row_index: self.delete_row_expense(idx),
                                     font=('Segoe UI', 8, 'bold'), bg='#e84118', fg='white', 
                                     relief='flat', activebackground='#c23616', width=8, height=1)
                delete_btn.pack(side='left', padx=2, fill='both', expand=True)
                
                # Store reference to button frame for cleanup
                if not hasattr(self, 'button_frames'):
                    self.button_frames = []
                self.button_frames.append(button_frame)
                
        except Exception as e:
            print(f"Error creating buttons: {e}")

    def edit_row_expense(self, row_index):
        """Edit a specific expense by row index"""
        if row_index < len(self.data[self.username]['expenses']):
            exp = self.data[self.username]['expenses'][row_index]
            # Custom edit dialog
            edit_win = tk.Toplevel(self)
            edit_win.title('Edit Expense')
            edit_win.geometry('350x200')
            edit_win.resizable(False, False)
            edit_win.configure(bg='#f5f6fa')
            
            tk.Label(edit_win, text='Amount:', font=('Segoe UI', 10), bg='#f5f6fa').grid(row=0, column=0, padx=10, pady=10, sticky='e')
            amount_var = tk.StringVar(value=str(exp['amount']))
            tk.Entry(edit_win, textvariable=amount_var, width=15, font=('Segoe UI', 10)).grid(row=0, column=1, padx=10, pady=10)
            
            tk.Label(edit_win, text='Category:', font=('Segoe UI', 10), bg='#f5f6fa').grid(row=1, column=0, padx=10, pady=10, sticky='e')
            category_var = tk.StringVar(value=exp['category'])
            category_combo = ttk.Combobox(edit_win, textvariable=category_var, values=['Food', 'Transport', 'Bills', 'Shopping', 'Other'], width=13, font=('Segoe UI', 10))
            category_combo.grid(row=1, column=1, padx=10, pady=10)
            
            tk.Label(edit_win, text='Note:', font=('Segoe UI', 10), bg='#f5f6fa').grid(row=2, column=0, padx=10, pady=10, sticky='e')
            note_var = tk.StringVar(value=exp['note'])
            tk.Entry(edit_win, textvariable=note_var, width=20, font=('Segoe UI', 10)).grid(row=2, column=1, padx=10, pady=10)
            
            def save_edit():
                try:
                    new_amount = float(amount_var.get())
                except ValueError:
                    messagebox.showerror('Error', 'Invalid amount')
                    return
                new_category = category_var.get() or 'Other'
                new_note = note_var.get()
                self.data[self.username]['expenses'][row_index] = {'amount': new_amount, 'category': new_category, 'note': new_note}
                save_json(DATA_FILE, self.data)
                self.refresh_expenses()
                self.update_summary()
                if self.get_remaining_budget() < 0:
                    messagebox.showwarning('Over Budget', 'You have exceeded your budget!')
                edit_win.destroy()
            
            def cancel_edit():
                edit_win.destroy()
            
            btn_frame = tk.Frame(edit_win, bg='#f5f6fa')
            btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
            tk.Button(btn_frame, text='Save', command=save_edit, font=('Segoe UI', 10, 'bold'), bg='#44bd32', fg='white', relief='flat', activebackground='#4cd137', width=10).pack(side='left', padx=5)
            tk.Button(btn_frame, text='Cancel', command=cancel_edit, font=('Segoe UI', 10, 'bold'), bg='#e84118', fg='white', relief='flat', activebackground='#c23616', width=10).pack(side='left', padx=5)

    def delete_row_expense(self, row_index):
        """Delete a specific expense by row index"""
        if row_index < len(self.data[self.username]['expenses']):
            exp = self.data[self.username]['expenses'][row_index]
            result = messagebox.askyesno('Confirm Delete', f'Are you sure you want to delete this expense?\nAmount: {exp["amount"]}\nCategory: {exp["category"]}\nNote: {exp["note"]}')
            if result:
                del self.data[self.username]['expenses'][row_index]
                save_json(DATA_FILE, self.data)
                self.refresh_expenses()
                self.update_summary()

    def on_tree_configure(self, event):
        """Handle treeview configuration changes"""
        # Refresh action buttons when treeview is resized
        self.refresh_action_buttons()

    def on_tree_click(self, event):
        """Handle treeview click events"""
        # Prevent row selection when clicking on action buttons
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == '#4':  # Actions column
                return "break"

    def on_tree_select(self, event):
        """Handle treeview selection events"""
        # Refresh action buttons when selection changes
        self.after(10, self.refresh_action_buttons)

    def on_tree_scroll(self, event):
        """Handle treeview scroll events"""
        # Refresh action buttons when scrolling
        self.after(50, self.refresh_action_buttons)

    def on_window_resize(self, event):
        """Handle window resize events"""
        # Only handle main window resize, not child widget resizes
        if event.widget == self:
            # Debounce the resize event to avoid too many refreshes
            if hasattr(self, '_resize_timer'):
                self.after_cancel(self._resize_timer)
            self._resize_timer = self.after(200, self.refresh_action_buttons)

    def refresh_action_buttons(self):
        """Refresh all action buttons in the treeview"""
        # Clear existing action buttons and frames
        for widget in self.tree.winfo_children():
            if isinstance(widget, tk.Frame):
                widget.destroy()
        
        # Clear stored button frame references
        if hasattr(self, 'button_frames'):
            self.button_frames.clear()
        
        # Recreate action buttons for all visible items
        for i, item in enumerate(self.tree.get_children()):
            self.create_row_actions(item, i)
        

    def set_budget(self):
        try:
            budget = float(self.budget_var.get())
            total_spent = sum(exp['amount'] for exp in self.data[self.username]['expenses'])
            self.data[self.username]['budget'] = budget + total_spent  # Set budget as remaining + spent
            save_json(DATA_FILE, self.data)
            self.update_summary()
            # Update the budget entry field to show the total budget
            self.budget_var.set(str(self.data[self.username]['budget']))
        except ValueError:
            messagebox.showerror('Error', 'Invalid budget amount')

    def add_budget(self):
        """Add to existing budget instead of setting a new one"""
        try:
            amount_to_add = float(self.add_budget_var.get())
            if amount_to_add <= 0:
                messagebox.showerror('Error', 'Please enter a positive amount to add')
                return
            
            # Add to the existing budget
            current_budget = self.data[self.username]['budget']
            new_budget = current_budget + amount_to_add
            self.data[self.username]['budget'] = new_budget
            
            save_json(DATA_FILE, self.data)
            self.update_summary()
            
            # Update the budget entry field to show the new total budget
            self.budget_var.set(str(new_budget))
            
            # Clear the add budget entry field
            self.add_budget_var.set('')
            
            messagebox.showinfo('Success', f'Added {amount_to_add:.2f} to your budget!\nNew total budget: {new_budget:.2f}')
            
        except ValueError:
            messagebox.showerror('Error', 'Invalid amount to add')
        except Exception as e:
            messagebox.showerror('Error', f'An error occurred: {str(e)}')

    def add_expense(self):
        try:
            amount = float(self.amount_var.get())
            category = self.category_var.get() or 'Other'
            note = self.note_var.get()
            
            # Validate input
            if amount <= 0:
                messagebox.showerror('Error', 'Amount must be greater than 0')
                return
                
            if not note.strip():
                messagebox.showerror('Error', 'Please enter a note for the expense')
                return
            
            self.data[self.username]['expenses'].append({'amount': amount, 'category': category, 'note': note})
            save_json(DATA_FILE, self.data)
            self.refresh_expenses()
            self.update_summary()
            self.amount_var.set('')
            self.note_var.set('')
            self.category_var.set('')
            
            # Success message
            messagebox.showinfo('Success', f'Expense added successfully!\nAmount: {amount}\nCategory: {category}\nNote: {note}')
            
            # Over budget check
            if self.get_remaining_budget() < 0:
                messagebox.showwarning('Over Budget', 'You have exceeded your budget!')
                
        except ValueError:
            messagebox.showerror('Error', 'Please enter a valid amount')
        except Exception as e:
            messagebox.showerror('Error', f'An error occurred: {str(e)}')

    def refresh_expenses(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        for i, exp in enumerate(self.data[self.username]['expenses']):
            item = self.tree.insert('', 'end', values=(exp['amount'], exp['category'], exp['note'], ''))
            # Create action buttons for each row
            self.create_row_actions(item, i)
        
        # Redraw pie chart
        if hasattr(self, 'pie_canvas') and self.pie_canvas:
            self.pie_canvas.get_tk_widget().destroy()
        if hasattr(self, 'right_frame'):
            self.draw_pie_chart(self.right_frame)

    def update_summary(self):
        total = sum(exp['amount'] for exp in self.data[self.username]['expenses'])
        budget = self.data[self.username]['budget']
        left = budget - total
        
        # Update summary cards
        if hasattr(self, 'total_spent_var'):
            self.total_spent_var.set(f'{total:.2f}')
        if hasattr(self, 'remaining_var'):
            self.remaining_var.set(f'{left:.2f}')
        if hasattr(self, 'budget_card_var'):
            self.budget_card_var.set(f'{budget:.2f}')
        
        # Update the old summary text (keeping for backward compatibility)
        self.summary_var.set(f'Total Spent: {total:.2f} / Budget: {budget:.2f} | Remaining: {left:.2f}')
        
        # Update smart tips
        self.update_smart_tip()

    def edit_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo('Edit Expense', 'Please select an expense to edit.')
            return
        idx = self.tree.index(selected[0])
        exp = self.data[self.username]['expenses'][idx]
        # Custom edit dialog
        edit_win = tk.Toplevel(self)
        edit_win.title('Edit Expense')
        edit_win.geometry('350x200')
        edit_win.resizable(False, False)
        tk.Label(edit_win, text='Amount:', font=('Segoe UI', 10)).grid(row=0, column=0, padx=10, pady=10, sticky='e')
        amount_var = tk.StringVar(value=str(exp['amount']))
        tk.Entry(edit_win, textvariable=amount_var, width=15, font=('Segoe UI', 10)).grid(row=0, column=1, padx=10, pady=10)
        tk.Label(edit_win, text='Category:', font=('Segoe UI', 10)).grid(row=1, column=0, padx=10, pady=10, sticky='e')
        category_var = tk.StringVar(value=exp['category'])
        category_combo = ttk.Combobox(edit_win, textvariable=category_var, values=['Food', 'Transport', 'Bills', 'Shopping', 'Other'], width=13, font=('Segoe UI', 10))
        category_combo.grid(row=1, column=1, padx=10, pady=10)
        tk.Label(edit_win, text='Note:', font=('Segoe UI', 10)).grid(row=2, column=0, padx=10, pady=10, sticky='e')
        note_var = tk.StringVar(value=exp['note'])
        tk.Entry(edit_win, textvariable=note_var, width=20, font=('Segoe UI', 10)).grid(row=2, column=1, padx=10, pady=10)
        def save_edit():
            try:
                new_amount = float(amount_var.get())
            except ValueError:
                messagebox.showerror('Error', 'Invalid amount')
                return
            new_category = category_var.get() or 'Other'
            new_note = note_var.get()
            self.data[self.username]['expenses'][idx] = {'amount': new_amount, 'category': new_category, 'note': new_note}
            save_json(DATA_FILE, self.data)
            self.refresh_expenses()
            self.update_summary()
            if self.get_remaining_budget() < 0:
                messagebox.showwarning('Over Budget', 'You have exceeded your budget!')
            edit_win.destroy()
        def cancel_edit():
            edit_win.destroy()
        btn_frame = tk.Frame(edit_win)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text='Save', command=save_edit, font=('Segoe UI', 10, 'bold'), bg='#44bd32', fg='white', relief='flat', activebackground='#4cd137', width=10).pack(side='left', padx=5)
        tk.Button(btn_frame, text='Cancel', command=cancel_edit, font=('Segoe UI', 10, 'bold'), bg='#e84118', fg='white', relief='flat', activebackground='#c23616', width=10).pack(side='left', padx=5)

    def delete_expense(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo('Delete Expense', 'Please select an expense to delete.')
            return
        idx = self.tree.index(selected[0])
        exp = self.data[self.username]['expenses'][idx]
        
        # Show confirmation dialog
        result = messagebox.askyesno('Confirm Delete', 
                                   f'Are you sure you want to delete this expense?\n\n'
                                   f'Amount: {exp["amount"]}\n'
                                   f'Category: {exp["category"]}\n'
                                   f'Note: {exp["note"]}')
        
        if result:
            del self.data[self.username]['expenses'][idx]
            save_json(DATA_FILE, self.data)
            self.refresh_expenses()
            self.update_summary()
            messagebox.showinfo('Success', 'Expense deleted successfully!')

    def logout(self):
        self.username = None
        self.data = None
        self.withdraw()
        self.auth_window = AuthWindow(self, self.on_login_success)

    def draw_pie_chart(self, parent):
        # Prepare data
        user_data = self.data[self.username]
        budget = user_data.get('budget', 0)
        expenses = user_data['expenses']
        category_totals = {}
        for exp in expenses:
            category_totals[exp['category']] = category_totals.get(exp['category'], 0) + exp['amount']
        total_spent = sum(category_totals.values())
        remaining = max(budget - total_spent, 0)
        labels = list(category_totals.keys())
        sizes = list(category_totals.values())
        colors = plt.cm.Paired.colors[:len(labels)]
        if remaining > 0:
            labels.append('Remaining')
            sizes.append(remaining)
            colors = list(colors) + ['#dcdde1']
        if not labels:
            labels = ['No Data']
            sizes = [1]
            colors = ['#dcdde1']
        fig, ax = plt.subplots(figsize=(4, 4), dpi=80)
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90, textprops={'fontsize': 10})
        ax.set_title('Expenses by Category', fontsize=12)
        fig.tight_layout()
        if parent is None:
            parent = self
        self.pie_canvas = FigureCanvasTkAgg(fig, master=parent)
        self.pie_canvas.draw()
        self.pie_canvas.get_tk_widget().pack(fill='both', expand=True, pady=20)

if __name__ == '__main__':
    try:
        print("Starting Budget App...")
        app = BudgetApp()
        print("Budget App created successfully")
        
        # For testing: bypass authentication and show UI directly
        import sys
        if len(sys.argv) > 1 and sys.argv[1] == '--test':
            print("Test mode: bypassing authentication")
            app.username = 'test_user'
            app.data = {'test_user': {'budget': 10000, 'expenses': []}}
            app.deiconify()
            app.build_ui()
            app.lift()
            app.focus_force()
            print("Test UI should now be visible")
        
        app.mainloop()
        print("Budget App closed")
    except Exception as e:
        print(f"Error starting Budget App: {e}")
        import traceback
        traceback.print_exc() 