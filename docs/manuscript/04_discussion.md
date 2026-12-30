# Discussion and limitations

A reader can reproduce the change in uncertainty while disagreeing with the
coefficient assumptions. One useful sensitivity check is to hold the recorded
usage fixed, vary the cost assigned to a cache read and examine how much
probability moves between the two highest ranges. Cache reads are frequent
enough in this session to warrant that check.

Comparisons across sessions also need a common question and a consistent
definition of a step. Shifting a window boundary can move a request from
writing to review without changing the underlying usage. Changing the initial
probabilities can alter the reported information gain even when the usage
records stay fixed. Report those choices alongside any comparison of workflows.
