# Conflict Resolution

Central stock and FIFO operations must use transactions/row locks. If synchronization
detects insufficient stock or another server conflict, `apps.sync.views` records a
`SyncRecord`/`SyncConflict` rather than deleting or silently accepting the transaction.

Manager resolution is not fully implemented. The conflict model supports status,
resolution text, deciding user and decision timestamp, but an authorized resolution
workflow/UI is not yet complete.

The conflict protocol must never silently accept a negative stock balance or delete
either device transaction.
