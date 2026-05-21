from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'user'

    user_id    = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(150), unique=True, nullable=False)
    password   = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    groups_created  = db.relationship('Group',       backref='creator',   lazy='dynamic',
                                       foreign_keys='Group.created_by')
    memberships     = db.relationship('GroupMember', backref='user',      lazy='dynamic',
                                       cascade='all, delete-orphan')
    tasks_assigned  = db.relationship('Task',        backref='assignee',  lazy='dynamic',
                                       foreign_keys='Task.assigned_to')
    tasks_created   = db.relationship('Task',        backref='creator',   lazy='dynamic',
                                       foreign_keys='Task.created_by')

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, raw):
        return check_password_hash(self.password, raw)


class Group(db.Model):
    __tablename__ = 'group'

    group_id   = db.Column(db.Integer, primary_key=True)
    group_name = db.Column(db.String(100), nullable=False)
    join_code  = db.Column(db.String(50),  unique=True, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    members = db.relationship('GroupMember', backref='group', lazy='dynamic',
                               cascade='all, delete-orphan')
    tasks   = db.relationship('Task',        backref='group', lazy='dynamic',
                               cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'group_id':   self.group_id,
            'group_name': self.group_name,
            'join_code':  self.join_code,
            'created_by': self.created_by,
            'created_at': str(self.created_at),
        }


class GroupMember(db.Model):
    __tablename__ = 'group_member'

    member_id = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer, db.ForeignKey('user.user_id'),   nullable=False)
    group_id  = db.Column(db.Integer, db.ForeignKey('group.group_id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'member_id': self.member_id,
            'user_id':   self.user_id,
            'group_id':  self.group_id,
            'joined_at': str(self.joined_at),
        }


class Task(db.Model):
    __tablename__    = 'task'
    STATUS_CHOICES   = ['Todo', 'In Progress', 'Done']
    PRIORITY_CHOICES = ['Low', 'Medium', 'High']

    task_id     = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text,        nullable=True)
    status      = db.Column(db.String(20),  nullable=False, default='Todo')
    priority    = db.Column(db.String(10),  nullable=False, default='Medium')
    deadline    = db.Column(db.DateTime,    nullable=True)
    group_id    = db.Column(db.Integer, db.ForeignKey('group.group_id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('user.user_id'),   nullable=False)
    created_by  = db.Column(db.Integer, db.ForeignKey('user.user_id'),   nullable=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def is_overdue(self):
        if self.deadline and self.status != 'Done':
            return self.deadline < datetime.utcnow()
        return False

    def to_dict(self):
        return {
            'task_id':     self.task_id,
            'title':       self.title,
            'description': self.description,
            'status':      self.status,
            'priority':    self.priority,
            'deadline':    str(self.deadline) if self.deadline else None,
            'group_id':    self.group_id,
            'assigned_to': self.assigned_to,
            'created_by':  self.created_by,
            'created_at':  str(self.created_at),
        }