/* Synthetic C snippet written for testing structural matching.
 * It is not copied from any Linux Kernel file. */
void reset_device(struct device *dev) {
    unsigned long flags;
    spin_lock_irqsave(&dev->lock, flags);
    dev->state = 0;
    spin_unlock_irqrestore(&dev->lock, flags);
}
