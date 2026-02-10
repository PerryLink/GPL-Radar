// 变量重命名后的版本(结构相同)

int schedule_task(struct task_struct *t) {
    unsigned long f;
    struct rq *queue;

    queue = task_rq_lock(t, &f);

    if (t->state == TASK_RUNNING) {
        activate_task(queue, t, 0);
        check_preempt_curr(queue, t, 0);
    }

    task_rq_unlock(queue, t, &f);
    return 0;
}
