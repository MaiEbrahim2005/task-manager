from functools import wraps
from flask import (Blueprint, render_template, redirect, url_for,
                   request, flash, session, jsonify)
from app.models import db, Group, GroupMember, Task, User

# 💡 تم نقل التعريف هنا فوق الـ Routes مباشرة
groups_bp = Blueprint('groups', __name__, url_prefix='/groups')


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


# ── GET /groups ───────────────────────────────────────────────────────────────
@groups_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    user_id = session['user_id']

    # POST: إنشاء جروب جديد
    if request.method == 'POST':
        group_name = request.form.get('group_name', '').strip()
        join_code   = request.form.get('join_code',   '').strip()

        if not group_name or not join_code:
            flash('Group name and join code are required.', 'error')
            return redirect(url_for('groups.index'))

        if Group.query.filter_by(join_code=join_code).first():
            flash('Join code already taken.', 'error')
            return redirect(url_for('groups.index'))

        # بنعمل commit فوراً عشان الـ group_id يتولد وميحصلش Lock للداتابيز
        group = Group(group_name=group_name, join_code=join_code, created_by=user_id)
        db.session.add(group)
        db.session.commit() 

        member = GroupMember(user_id=user_id, group_id=group.group_id)
        db.session.add(member)
        db.session.commit()

        flash(f'Group "{group_name}" created!', 'success')
        return redirect(url_for('groups.index'))

    # GET: جيب الجروبات اللي اليوزر عضو فيها
    memberships = GroupMember.query.filter_by(user_id=user_id).all()
    group_ids   = [m.group_id for m in memberships]
    groups      = Group.query.filter(Group.group_id.in_(group_ids)).all()

    groups_data = []
    for g in groups:
        task_count   = Task.query.filter_by(group_id=g.group_id).count()
        member_count = GroupMember.query.filter_by(group_id=g.group_id).count()
        groups_data.append({
            'group':        g,
            'task_count':   task_count,
            'member_count': member_count,
        })

    return render_template('groups.html', groups_data=groups_data)


# ── GET /groups/<id> ── صفحة الجروب الداخلية ─────────────────────────────────
@groups_bp.route('/<int:group_id>')
@login_required
def detail(group_id):
    user_id = session['user_id']

    membership = GroupMember.query.filter_by(
        user_id=user_id, group_id=group_id
    ).first()
    if not membership:
        flash('You are not a member of this group.', 'error')
        return redirect(url_for('groups.index'))

    group = Group.query.get_or_404(group_id)

    members_data = []
    members_query = db.session.query(User, GroupMember)\
        .join(GroupMember, GroupMember.user_id == User.user_id)\
        .filter(GroupMember.group_id == group_id).all()

    for user, gm in members_query:
        user_tasks = Task.query.filter_by(
            group_id=group_id, assigned_to=user.user_id
        ).all()
        members_data.append({
            'user':        user,
            'joined_at':   gm.joined_at,
            'tasks':       user_tasks,
            'total':       len(user_tasks),
            'done':        sum(1 for t in user_tasks if t.status == 'Done'),
            'in_progress': sum(1 for t in user_tasks if t.status == 'In Progress'),
            'todo':        sum(1 for t in user_tasks if t.status == 'Todo'),
        })

    all_tasks = Task.query.filter_by(group_id=group_id).all()
    stats = {
        'total':       len(all_tasks),
        'todo':        sum(1 for t in all_tasks if t.status == 'Todo'),
        'in_progress': sum(1 for t in all_tasks if t.status == 'In Progress'),
        'done':        sum(1 for t in all_tasks if t.status == 'Done'),
    }

    is_creator = (group.created_by == user_id)

    return render_template(
        'group_detail.html',
        group=group,
        members_data=members_data,
        stats=stats,
        is_creator=is_creator,
    )


# ── JOIN /groups/join ─────────────────────────────────────────────────────────
@groups_bp.route('/join', methods=['POST'])
@login_required
def join():
    user_id   = session['user_id']
    join_code = request.form.get('join_code', '').strip()

    group = Group.query.filter_by(join_code=join_code).first()
    if not group:
        flash('Invalid join code.', 'error')
        return redirect(url_for('groups.index'))

    already = GroupMember.query.filter_by(
        user_id=user_id, group_id=group.group_id
    ).first()
    if already:
        flash('You are already a member of this group.', 'error')
        return redirect(url_for('groups.index'))

    db.session.add(GroupMember(user_id=user_id, group_id=group.group_id))
    db.session.commit()
    flash(f'Joined "{group.group_name}" successfully!', 'success')
    return redirect(url_for('groups.index'))


# ── DELETE /groups/delete/<id> ────────────────────────────────────────────────
@groups_bp.route('/delete/<int:group_id>', methods=['POST'])
@login_required
def delete(group_id):
    group = Group.query.filter_by(
        group_id=group_id, created_by=session['user_id']
    ).first_or_404()

    db.session.delete(group)
    db.session.commit()
    flash(f'Group "{group.group_name}" deleted.', 'info')
    return redirect(url_for('groups.index'))


# ── GET /groups/<id>/members ──────────────────────────────────────────────────
@groups_bp.route('/<int:group_id>/members')
@login_required
def members(group_id):
    group   = Group.query.get_or_404(group_id)
    members = db.session.query(User, GroupMember)\
        .join(GroupMember, GroupMember.user_id == User.user_id)\
        .filter(GroupMember.group_id == group_id).all()

    return jsonify({
        'group':   group.to_dict(),
        'members': [{'name': u.name, 'email': u.email,
                     'joined_at': str(gm.joined_at)} for u, gm in members]
    })