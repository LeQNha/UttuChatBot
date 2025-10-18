from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pickle

samples = [
    # GET_PROJECT_PROGRESS
    ("project progress", "GET_PROJECT_PROGRESS"),
    ("how far are we on the project", "GET_PROJECT_PROGRESS"),
    ("How many tasks are completed now","GET_PROJECT_PROGRESS"),
    ("Is this project going well","GET_PROJECT_PROGRESS"),
    ("Show me the project's progress","GET_PROJECT_PROGRESS"),

    # GET_TASK_DONE
    ("liệt kê task đã hoàn thành", "GET_TASK_DONE"),
    ("which tasks are done", "GET_TASK_DONE"),
    ("show completed tasks", "GET_TASK_DONE"),

    # GET_TASK_OVERDUE
    ("task nào bị trễ", "GET_TASK_OVERDUE"),
    ("any overdue task", "GET_TASK_OVERDUE"),
    ("công việc nào hết hạn", "GET_TASK_OVERDUE"),
    ("Which task is overdue", "GET_TASK_OVERDUE"),
    ("Is the project behind schedule", "GET_TASK_OVERDUE"),

    # GET_TASK_COUNT
    ("bao nhiêu task trong dự án", "GET_TASK_COUNT"),
    ("tổng số công việc", "GET_TASK_COUNT"),

    # GET_TASK_PENDING
    ("task đang làm", "GET_TASK_PENDING"),
    ("in progress tasks", "GET_TASK_PENDING"),

    # GET_PROJECT_MEMBERS
    ("members", "GET_PROJECT_MEMBERS"),
    ("all members", "GET_PROJECT_MEMBERS"),
    ("who are the members", "GET_PROJECT_MEMBERS"),
    ("show all members", "GET_PROJECT_MEMBERS"),
    ("list project members", "GET_PROJECT_MEMBERS"),
    ("who are the members", "GET_PROJECT_MEMBERS"),
    ("give me all members", "GET_PROJECT_MEMBERS"),
    ("show members in this project", "GET_PROJECT_MEMBERS"),

    # GET_MEMBER_STATS
    ("who has the most tasks", "GET_MEMBER_STATS"),
    ("who completed the most tasks this week", "GET_MEMBER_STATS"),
    ("which member is overloaded", "GET_MEMBER_STATS"),
    ("is there anyone without a task", "GET_MEMBER_STATS"),
    ("what is the performance of each member", "GET_MEMBER_STATS"),
    ("what is the average number of completed tasks per member", "GET_MEMBER_STATS"),
    ("who is the most efficient member", "GET_MEMBER_STATS"),
    ("how many tasks does lan have", "GET_MEMBER_STATS"),

    # GET_MEMBER_TASKS
    ("what tasks is minh responsible for", "GET_MEMBER_TASKS"),
    ("which tasks are assigned to tuan", "GET_MEMBER_TASKS"),
    ("what is lan working on", "GET_MEMBER_TASKS"),

    # GET_TEAM_VELOCITY
    ("team velocity", "GET_TEAM_VELOCITY"),
    ("average completion time", "GET_TEAM_VELOCITY"),
    ("how long does a task take", "GET_TEAM_VELOCITY"),
    ("team progress this week", "GET_TEAM_VELOCITY"),
    ("compare progress to last week", "GET_TEAM_VELOCITY"),
    ("lan average completion time", "GET_TEAM_VELOCITY"),
    ("how many tasks completed this week", "GET_TEAM_VELOCITY"),
    ("compare velocity to last week", "GET_TEAM_VELOCITY"),
    ("team velocity", "GET_TEAM_VELOCITY"),
    ("how is our performance this week", "GET_TEAM_VELOCITY"),
    ("is the team faster than last week", "GET_TEAM_VELOCITY"),
    ("how efficient are we this week", "GET_TEAM_VELOCITY"),

    # CREATE_TASK
    ("create a new task", "CREATE_TASK"),
    ("add a task", "CREATE_TASK"),
    # “Create a new task with title study description learn english due at 13:00 on 2025-10-20”
    # “Create a new task with title study due at 13:00 on 2025-10-20”
    # “Create a new task with title study english description practice speaking”
    # “Add a task called prepare report about project results due at 18:30 on 2025-10-22”
          
]

X_train, y_train = zip(*samples)

vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
X_vec = vectorizer.fit_transform(X_train)

clf = LogisticRegression(max_iter=300)
clf.fit(X_vec, y_train)

# Lưu model
with open("core/intent_model.pkl", "wb") as f:
    pickle.dump((vectorizer, clf), f)

print("✅ Intent model trained and saved successfully!")
