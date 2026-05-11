import tkinter as tk
from tkinter import messagebox
from database_module import DatabaseManager
class AuthenticationGUI:
    def __init__(self, on_login_success=None):
        self.root = tk.Tk()
        self.root.title("System Monitor - Authentication")
        
        # 14-inch friendly size
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.resizable(True, True)
        
        self.db = DatabaseManager()
        self.current_user = None
        self.on_login_success = on_login_success
        
        self.colors = {
            'bg': '#1a1a2e',
            'card': '#16213e',
            'accent': '#00d4ff',
            'text': '#ffffff',
            'text_dim': '#94a3b8',
            'success': '#00ff88',
            'error': '#ff6b6b'
        }
        
        self.root.configure(bg=self.colors['bg'])
        self.show_login()

    # ---------- COMMON SCROLLABLE LAYOUT ----------
    def create_scrollable_page(self):
        self.clear_window()

        canvas = tk.Canvas(self.root, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.root, orient="vertical", command=canvas.yview)

        frame = tk.Frame(canvas, bg=self.colors['bg'])

        frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=frame, anchor="nw")

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        canvas.bind_all("<MouseWheel>",
            lambda e: canvas.yview_scroll(-1 * (e.delta // 120), "units"))

        return frame

    def clear_window(self):
        for w in self.root.winfo_children():
            w.destroy()

    # ---------- LOGIN ----------
    def show_login(self):
        main = self.create_scrollable_page()

        tk.Label(main, text="⚡", font=("Segoe UI", 48),
                 bg=self.colors['bg'], fg=self.colors['accent']).pack(pady=10)

        tk.Label(main, text="System Monitor", font=("Segoe UI", 24, "bold"),
                 bg=self.colors['bg'], fg=self.colors['text']).pack(anchor="w", padx=500)

        tk.Label(main, text="Login to your account",
                 bg=self.colors['bg'], fg=self.colors['text_dim']).pack(pady=10)

        card = tk.Frame(main, bg=self.colors['card'])
        card.pack(padx=40, pady=20, fill="x")

        form = tk.Frame(card, bg=self.colors['card'])
        form.pack(padx=30, pady=30)

        tk.Label(form, text="Username", bg=self.colors['card'],
                 fg=self.colors['text']).pack(anchor="w")

        self.login_username = tk.Entry(form, bg=self.colors['bg'],
                                       fg=self.colors['text'], relief="flat")
        self.login_username.pack(fill="x", ipady=8, pady=10)

        tk.Label(form, text="Password", bg=self.colors['card'],
                 fg=self.colors['text']).pack(anchor="w")

        self.login_password = tk.Entry(form, show="●",
                                       bg=self.colors['bg'], fg=self.colors['text'], relief="flat")
        self.login_password.pack(fill="x", ipady=8, pady=10)

        tk.Button(form, text="Login", bg=self.colors['accent'],
                  fg=self.colors['bg'], font=("Segoe UI", 12, "bold"),
                  command=self.handle_login).pack(fill="x", ipady=10, pady=10)

        # Forgot password link
        forgot_link = tk.Label(form, text="🔑 Forgot Password?",
                              font=("Segoe UI", 9, "underline"),
                              bg=self.colors['card'],
                              fg=self.colors['accent'],
                              cursor="hand2")
        forgot_link.pack(pady=(5, 0))
        forgot_link.bind("<Button-1>", lambda e: self.show_forgot_password())

        tk.Button(main, text="Create New Account",
                  bg=self.colors['card'], fg=self.colors['accent'],
                  command=self.show_signup).pack(pady=10, ipadx=10, ipady=5)

    # ---------- SIGNUP ----------
    def show_signup(self):
        main = self.create_scrollable_page()

        tk.Label(main, text="Create Account",
                 font=("Segoe UI", 24, "bold"),
                 bg=self.colors['bg'], fg=self.colors['text']).pack(anchor="w", padx=500)

        card = tk.Frame(main, bg=self.colors['card'])
        card.pack(padx=40, pady=20, fill="x")

        form = tk.Frame(card, bg=self.colors['card'])
        form.pack(padx=30, pady=30)

        fields = [
            ("Full Name", "signup_fullname"),
            ("Username", "signup_username"),
            ("Email", "signup_email"),
            ("Password", "signup_password"),
            ("Confirm Password", "signup_confirm")
        ]

        for label, var in fields:
            tk.Label(form, text=label, bg=self.colors['card'],
                     fg=self.colors['text']).pack(anchor="w")

            entry = tk.Entry(form, bg=self.colors['bg'],
                             fg=self.colors['text'], relief="flat")
            if "Password" in label:
                entry.config(show="●")

            entry.pack(fill="x", ipady=8, pady=8)
            setattr(self, var, entry)

        tk.Button(form, text="Create Account",
                  bg=self.colors['accent'], fg=self.colors['bg'],
                  font=("Segoe UI", 12, "bold"),
                  command=self.handle_signup).pack(fill="x", ipady=10, pady=10)

        tk.Button(main, text="Back to Login",
                  fg=self.colors['accent'], bg=self.colors['bg'],
                  command=self.show_login).pack(pady=10)

    # ---------- FORGOT PASSWORD ----------
    def show_forgot_password(self):
        """Show forgot password screen"""
        main = self.create_scrollable_page()

        tk.Label(main, text="🔑", font=("Segoe UI", 48),
                 bg=self.colors['bg'], fg=self.colors['accent']).pack(pady=10)

        tk.Label(main, text="Reset Password",
                 font=("Segoe UI", 24, "bold"),
                 bg=self.colors['bg'], fg=self.colors['text']).pack(anchor="w", padx=500)

        tk.Label(main, text="Enter your username and email to reset password",
                 font=("Segoe UI", 10),
                 bg=self.colors['bg'], fg=self.colors['text_dim']).pack(pady=10)

        card = tk.Frame(main, bg=self.colors['card'])
        card.pack(padx=40, pady=20, fill="x")

        form = tk.Frame(card, bg=self.colors['card'])
        form.pack(padx=30, pady=30)

        # Username field
        tk.Label(form, text="Username", bg=self.colors['card'],
                 fg=self.colors['text']).pack(anchor="w")

        self.forgot_username = tk.Entry(form, bg=self.colors['bg'],
                                        fg=self.colors['text'], relief="flat")
        self.forgot_username.pack(fill="x", ipady=8, pady=10)

        # Email field
        tk.Label(form, text="Email", bg=self.colors['card'],
                 fg=self.colors['text']).pack(anchor="w")

        self.forgot_email = tk.Entry(form, bg=self.colors['bg'],
                                     fg=self.colors['text'], relief="flat")
        self.forgot_email.pack(fill="x", ipady=8, pady=10)

        # New password field
        tk.Label(form, text="New Password", bg=self.colors['card'],
                 fg=self.colors['text']).pack(anchor="w")

        self.forgot_new_password = tk.Entry(form, show="●",
                                            bg=self.colors['bg'],
                                            fg=self.colors['text'], relief="flat")
        self.forgot_new_password.pack(fill="x", ipady=8, pady=10)

        # Confirm password field
        tk.Label(form, text="Confirm New Password", bg=self.colors['card'],
                 fg=self.colors['text']).pack(anchor="w")

        self.forgot_confirm_password = tk.Entry(form, show="●",
                                                bg=self.colors['bg'],
                                                fg=self.colors['text'], relief="flat")
        self.forgot_confirm_password.pack(fill="x", ipady=8, pady=10)

        # Reset button
        tk.Button(form, text="Reset Password",
                  bg=self.colors['success'],
                  fg=self.colors['bg'],
                  font=("Segoe UI", 12, "bold"),
                  command=self.handle_forgot_password).pack(fill="x", ipady=10, pady=10)

        # Back to login button
        tk.Button(main, text="← Back to Login",
                  bg=self.colors['card'],
                  fg=self.colors['accent'],
                  command=self.show_login).pack(pady=10, ipadx=10, ipady=5)

    # ---------- ACTIONS ----------
    def handle_login(self):
        u = self.login_username.get().strip()
        p = self.login_password.get()
        if not u or not p:
            messagebox.showerror("Error", "Fill all fields")
            return

        success, msg, user = self.db.login_user(u, p)
        if success:
            self.current_user = user
            self.open_dashboard()
        else:
            messagebox.showerror("Login Failed", msg)

    def handle_signup(self):
        data = [
            self.signup_fullname.get(),
            self.signup_username.get(),
            self.signup_email.get(),
            self.signup_password.get(),
            self.signup_confirm.get()
        ]
        if "" in data:
            messagebox.showerror("Error", "Fill all fields")
            return
        if data[3] != data[4]:
            messagebox.showerror("Error", "Passwords do not match")
            return
        success, msg, _ = self.db.register_user(data[1], data[2], data[3], data[0])
        if success:
            messagebox.showinfo("Success", msg)
            self.show_login()
        else:
            messagebox.showerror("Error", msg)
    def handle_forgot_password(self):
        """Handle password reset"""
        username = self.forgot_username.get().strip()
        email = self.forgot_email.get().strip()
        new_password = self.forgot_new_password.get()
        confirm_password = self.forgot_confirm_password.get()
        # Validation
        if not username or not email or not new_password or not confirm_password:
            messagebox.showerror("Error", "Please fill all fields")
            return
        if new_password != confirm_password:
            messagebox.showerror("Error", "Passwords do not match")
            return
        if len(new_password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters long")
            return
        # Try to reset password
        success, message = self.db.reset_password(username, email, new_password)
        if success:
            messagebox.showinfo("Success", message)
            self.show_login()
        else:
            messagebox.showerror("Error", message)
    def open_dashboard(self):
        self.root.destroy()
        if self.on_login_success is not None:
            self.on_login_success(self.current_user, self.db)
            return
        # Fallback for standalone execution
        from main import launch_dashboard
        launch_dashboard(self.current_user, self.db)
    def run(self):
        self.root.mainloop()
if __name__ == "__main__":
    AuthenticationGUI().run()