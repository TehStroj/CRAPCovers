[All guides](README.md) · [Deutsch](../de/partial.md) · [Nederlands](../nl/partial.md)

C.R.A.P. Covers 2.2.0 · Work with larger collections

# When only part of a batch succeeds

The screenshot shows two test files. Ready was writable and Locked was read-only. This explains why the button offers to change just one file. Check the individual rows for the cause in Your batch.

> Before applying, check the filenames and keep automatic backups on. For a first attempt, use copies of Your files. [Undo the wrong cover](undo.md)

## 1. Read both rows

**Review changes** reported **1 verified · 1 failed**. The second row said **File is read only**.

You can close the review and resolve the problem first, or continue with only the verified files.

[![Ready passed review and Locked failed as read-only. The apply button counts one file.](../images/14-retry.png)](../images/14-retry.png)

The button counts verified files. Read the red row separately. · [Open full-size screenshot](../images/14-retry.png)

## 2. Understand the result

With backups on, **Apply to 1 file** changed Ready alone. **1 completed · 0 failed** describes that one attempt.

Locked was excluded in Review. A file changed since review can also fail at apply time.

## 3. Pause safely

In a long run, **Stop after current file** leaves completed edits in place.

If You lose the tab, reconnect and check progress, history and the actual files before retrying.

## 4. Retry only what remains

Check the results and any backup entries. Resolve the cause for the remaining files, for example by working with a writable copy in a writable folder.

Reload, choose **Clear** if needed, then select only unfinished files. Check the names and preview again. In the example only Locked still needed the picture.

> With **Add artwork, keep existing**, repeating a successful edit may create duplicates.

## Related guides

- [Undo the wrong cover](undo.md)
- [What does “verified” mean?](verify.md)
- [Report an unexpected result](report.md)

---

← [Previous · How much space for 1,000 covers?](cost.md)

[Next · Save a laptop and a desktop layout](layouts.md) →
