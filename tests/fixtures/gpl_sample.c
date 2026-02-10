// 示例 GPL 代码片段(用于测试)
// 这不是真实的 Linux Kernel 代码,仅用于演示

int schedule_task(struct task_struct *task) {
    unsigned long flags;
    struct rq *rq;

    rq = task_rq_lock(task, &flags);

    if (task->state == TASK_RUNNING) {
        activate_task(rq, task, 0);
        check_preempt_curr(rq, task, 0);
    }

    task_rq_unlock(rq, task, &flags);
    return 0;
}
