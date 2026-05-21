from datetime import datetime
from functools import wraps
from flask import (Blueprint, render_template, redirect, url_for,
                   request, flash, session, jsonify)
from app.models import db, Task, Group, GroupMember, User

tasks_bp = Blueprint('tasks', __name__, url_prefix='/tasks')


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def get_user_groups(user_id):
    """جيب الجروبات اللي اليوزر عضو فيها"""
    memberships = GroupMember.query.filter_by(user_id=user_id).all()
    group_ids   = [m.group_id for m in memberships]
    return Group.query.filter(Group.group_id.in_(group_ids)).all()


# ── Dashboard ─────────────────────────────────────────────────────────────────
@tasks_bp.route('/dashboard')
@login_required
def dashboard():
    user_id         = session['user_id']
    status_filter   = request.args.get('status',   '')
    priority_filter = request.args.get('priority', '')
    group_filter    = request.args.get('group',    '')
    search_q        = request.args.get('q',        '').strip()

    # جيب التاسكات المتعملة لليوزر ده
    query = Task.query.filter_by(assigned_to=user_id)

    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)
    if group_filter:
        query = query.filter(Task.group_id == group_filter)
    if search_q:
        query = query.filter(Task.title.ilike(f'%{search_q}%'))

    tasks  = query.order_by(Task.created_at.desc()).all()
    groups = get_user_groups(user_id)
    users  = User.query.all()   # عشان تختار تاسيني لمين

    all_tasks = Task.query.filter_by(assigned_to=user_id).all()
    stats = {
        'total':       len(all_tasks),
        'todo':        sum(1 for t in all_tasks if t.status == 'Todo'),
        'in_progress': sum(1 for t in all_tasks if t.status == 'In Progress'),
        'done':        sum(1 for t in all_tasks if t.status == 'Done'),
        'overdue':     sum(1 for t in all_tasks if t.is_overdue()),
    }

    return render_template(
        'dashboard.html',
        tasks=tasks, groups=groups, users=users, stats=stats,
        status_filter=status_filter, priority_filter=priority_filter,
        group_filter=group_filter, search_q=search_q,
        today=datetime.utcnow().date()
    )


# ── Create Task ───────────────────────────────────────────────────────────────
@tasks_bp.route('/create', methods=['POST'])
@login_required
def create():
    user_id     = session['user_id']
    title       = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    status      = request.form.get('status',   'Todo')
    priority    = request.form.get('priority', 'Medium')
    deadline_str = request.form.get('deadline', '')
    group_id    = request.form.get('group_id')
    assigned_to = request.form.get('assigned_to') or user_id

    if not title:
        flash('Task title is required.', 'error')
        return redirect(url_for('tasks.dashboard'))

    if not group_id:
        flash('Please select a group.', 'error')
        return redirect(url_for('tasks.dashboard'))

    if status not in Task.STATUS_CHOICES:
        flash('Invalid status.', 'error')
        return redirect(url_for('tasks.dashboard'))

    if priority not in Task.PRIORITY_CHOICES:
        flash('Invalid priority.', 'error')
        return redirect(url_for('tasks.dashboard'))

    deadline = None
    if deadline_str:
        try:
            deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
        except ValueError:
            flash('Invalid date format.', 'error')
            return redirect(url_for('tasks.dashboard'))

    task = Task(
        title       = title,
        description = description,
        status      = status,
        priority    = priority,
        deadline    = deadline,
        group_id    = int(group_id),
        assigned_to = int(assigned_to),
        created_by  = user_id,
    )
    db.session.add(task)
    db.session.commit()
    flash(f'Task "{title}" created!', 'success')
    return redirect(url_for('tasks.dashboard'))


# ── Update Task ───────────────────────────────────────────────────────────────
@tasks_bp.route('/update/<int:task_id>', methods=['POST'])
@login_required
def update(task_id):
    task = Task.query.filter_by(
        task_id=task_id, created_by=session['user_id']
    ).first_or_404()

    task.title       = request.form.get('title',       task.title).strip()
    task.description = request.form.get('description', task.description).strip()

    new_status = request.form.get('status')
    if new_status and new_status in Task.STATUS_CHOICES:
        task.status = new_status

    new_priority = request.form.get('priority')
    if new_priority and new_priority in Task.PRIORITY_CHOICES:
        task.priority = new_priority

    assigned_to = request.form.get('assigned_to')
    if assigned_to:
        task.assigned_to = int(assigned_to)

    deadline_str = request.form.get('deadline', '')
    if deadline_str:
        try:
            task.deadline = datetime.strptime(deadline_str, '%Y-%m-%d')
        except ValueError:
            flash('Invalid date format.', 'error')
            return redirect(url_for('tasks.dashboard'))

    task.updated_at = datetime.utcnow()
    db.session.commit()
    flash('Task updated!', 'success')
    return redirect(url_for('tasks.dashboard'))


# ── Delete Task ───────────────────────────────────────────────────────────────
@tasks_bp.route('/delete/<int:task_id>', methods=['POST'])
@login_required
def delete(task_id):
    task = Task.query.filter_by(
        task_id=task_id, created_by=session['user_id']
    ).first_or_404()
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted.', 'info')
    return redirect(url_for('tasks.dashboard'))


# ── Toggle Status ─────────────────────────────────────────────────────────────
@tasks_bp.route('/toggle/<int:task_id>', methods=['POST'])
@login_required
def toggle_status(task_id):
    task = Task.query.filter_by(
        task_id=task_id, assigned_to=session['user_id']
    ).first_or_404()
    cycle = {'Todo': 'In Progress', 'In Progress': 'Done', 'Done': 'Todo'}
    task.status     = cycle.get(task.status, 'Todo')
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'status': task.status})

# ── Mark as Done ─────────────────────────────────────────────────────────────
@tasks_bp.route('/mark-done/<int:task_id>', methods=['POST'])
@login_required
def mark_done(task_id):
    task = Task.query.filter_by(task_id=task_id).first_or_404()
    user_id = session['user_id']
    if task.assigned_to != user_id and task.created_by != user_id:
        return jsonify({'error': 'Not authorized'}), 403
    task.status     = 'Done'
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'status': 'Done'})
