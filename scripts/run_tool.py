#!/usr/bin/env python3
"""
Orphan Branch Finder - GUI App
Manages local branches that don't have corresponding remote branches
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
from datetime import datetime
import threading


class GitBranchManager:

    def __init__(self, root):
        self.root = root
        self.root.title("Orphan Branch Finder")
        self.root.geometry("800x600")
        self.repo_path = ""
        self.branches_data = []

        self.setup_ui()

    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # Repository selection
        ttk.Label(main_frame, text="Repository Path:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        repo_frame = ttk.Frame(main_frame)
        repo_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        repo_frame.columnconfigure(0, weight=1)

        self.repo_entry = ttk.Entry(repo_frame, width=50)
        self.repo_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))

        ttk.Button(repo_frame, text="Browse", command=self.browse_repo).grid(row=0, column=1)

        # Refresh button
        ttk.Button(main_frame, text="Scan Branches", command=self.scan_branches).grid(row=1, column=0, columnspan=3,
                                                                                      pady=10)

        # Branches list
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Treeview for branches
        columns = ('Branch', 'Last Commit Date', 'Author', 'Subject')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)

        # Configure columns
        self.tree.heading('Branch', text='Branch Name')
        self.tree.heading('Last Commit Date', text='Last Commit Date')
        self.tree.heading('Author', text='Author')
        self.tree.heading('Subject', text='Last Commit Subject')

        self.tree.column('Branch', width=150)
        self.tree.column('Last Commit Date', width=150)
        self.tree.column('Author', width=120)
        self.tree.column('Subject', width=300)

        # Scrollbar for treeview
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=3, column=0, columnspan=3, pady=10)

        ttk.Button(buttons_frame, text="Switch to Branch", command=self.switch_branch).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(buttons_frame, text="Delete Branch", command=self.delete_branch).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(buttons_frame, text="Refresh List", command=self.scan_branches).pack(side=tk.LEFT)

        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Select a repository to scan for orphaned branches")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))

    def browse_repo(self):
        """Open file dialog to select repository directory"""
        directory = filedialog.askdirectory(title="Select Git Repository", initialdir=self.repo_entry.get().strip())
        if directory:
            self.repo_entry.delete(0, tk.END)
            self.repo_entry.insert(0, directory)
            self.repo_path = directory

    def run_git_command(self, command):
        """Run a git command in the repository directory"""
        try:
            result = subprocess.run(
                command,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True,
                encoding='utf-8',
                errors='replace'
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            raise Exception(f"Git command failed: {e.stderr.strip()}")

    def get_orphaned_branches(self):
        """Get list of local branches without remote tracking"""
        try:
            # Get all local branches
            local_branches = self.run_git_command(['git', 'branch', '--format=%(refname:short)'])
            local_branches = [b.strip() for b in local_branches.split('\n') if b.strip()]

            # Get all remote branches
            try:
                remote_branches = self.run_git_command(['git', 'branch', '-r', '--format=%(refname:short)'])
                remote_branches = [b.strip().replace('origin/', '') for b in remote_branches.split('\n') if
                                   b.strip() and not b.strip().endswith('HEAD')]
            except:
                remote_branches = []

            # Find orphaned branches (local branches without remote counterparts)
            orphaned = []
            for branch in local_branches:
                if branch not in remote_branches and branch != 'master' and branch != 'main':
                    orphaned.append(branch)

            return orphaned

        except Exception as e:
            raise Exception(f"Failed to get branches: {str(e)}")

    def get_branch_info(self, branch):
        """Get detailed information about a branch"""
        try:
            # Get last commit date
            date_cmd = ['git', 'log', '-1', '--format=%ci', branch]
            date_str = self.run_git_command(date_cmd)

            # Get author
            author_cmd = ['git', 'log', '-1', '--format=%an', branch]
            author = self.run_git_command(author_cmd)

            # Get commit subject
            subject_cmd = ['git', 'log', '-1', '--format=%s', branch]
            subject = self.run_git_command(subject_cmd)

            # Parse date
            commit_date = datetime.strptime(date_str[:19], '%Y-%m-%d %H:%M:%S')

            return {
                'branch': branch,
                'date': commit_date,
                'date_str': commit_date.strftime('%Y-%m-%d %H:%M'),
                'author': author,
                'subject': subject[:50] + ('...' if len(subject) > 50 else '')
            }

        except Exception as e:
            return {
                'branch': branch,
                'date': datetime.min,
                'date_str': 'Unknown',
                'author': 'Unknown',
                'subject': f'Error: {str(e)}'
            }

    def scan_branches(self):
        """Scan repository for orphaned branches"""
        repo_path = self.repo_entry.get().strip()
        if not repo_path:
            messagebox.showerror("Error", "Please select a repository path")
            return

        if not os.path.exists(repo_path):
            messagebox.showerror("Error", "Repository path does not exist")
            return

        if not os.path.exists(os.path.join(repo_path, '.git')):
            messagebox.showerror("Error", "Selected directory is not a Git repository")
            return

        self.repo_path = repo_path
        self.status_var.set("Scanning branches...")

        # Run scan in separate thread to prevent UI freezing
        def scan_thread():
            try:
                orphaned_branches = self.get_orphaned_branches()

                if not orphaned_branches:
                    self.root.after(0, lambda: self.status_var.set("No orphaned branches found"))
                    self.root.after(0, self.clear_tree)
                    return

                # Get detailed info for each branch
                branches_info = []
                for branch in orphaned_branches:
                    info = self.get_branch_info(branch)
                    branches_info.append(info)

                # Sort by date (the oldest first)
                branches_info.sort(key=lambda x: x['date'])

                self.branches_data = branches_info
                self.root.after(0, self.populate_tree)
                self.root.after(0, lambda: self.status_var.set(f"Found {len(branches_info)} orphaned branches"))

            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", str(e)))
                self.root.after(0, lambda: self.status_var.set("Error scanning branches"))

        threading.Thread(target=scan_thread, daemon=True).start()

    def clear_tree(self):
        """Clear the tree view"""
        for item in self.tree.get_children():
            self.tree.delete(item)

    def populate_tree(self):
        """Populate tree view with branch data"""
        self.clear_tree()

        for info in self.branches_data:
            self.tree.insert('', 'end', values=(
                info['branch'],
                info['date_str'],
                info['author'],
                info['subject']
            ))

    def get_selected_branch(self):
        """Get currently selected branch name"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a branch")
            return None

        item = self.tree.item(selection[0])
        return item['values'][0]

    def switch_branch(self):
        """Switch to selected branch"""
        branch = self.get_selected_branch()
        if not branch:
            return

        try:
            self.run_git_command(['git', 'checkout', branch])
            messagebox.showinfo("Success", f"Switched to branch '{branch}'")
            self.status_var.set(f"Switched to branch '{branch}'")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to switch branch: {str(e)}")

    def delete_branch(self):
        """Delete selected branch"""
        branch = self.get_selected_branch()
        if not branch:
            return

        # Confirm deletion
        if not messagebox.askyesno("Confirm Deletion",
                                   f"Are you sure you want to delete branch '{branch}'?\n\nThis action cannot be undone."):
            return

        try:
            # Check if we're currently on this branch
            current_branch = self.run_git_command(['git', 'branch', '--show-current'])
            if current_branch == branch:
                messagebox.showerror("Error", f"Cannot delete branch '{branch}' because it's currently checked out")
                return

            # Force delete the branch
            self.run_git_command(['git', 'branch', '-D', branch])
            messagebox.showinfo("Success", f"Branch '{branch}' has been deleted")

            # Refresh the list
            self.scan_branches()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete branch: {str(e)}")


def main():
    root = tk.Tk()
    app = GitBranchManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()