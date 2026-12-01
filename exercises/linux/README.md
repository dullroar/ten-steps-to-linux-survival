# Practice directory

The examples in the book use the folders `Foo` and `Invoices`. This page shows how to make them in a safe place, restore them and start again.

## Start

From the book directory, run:

```sh
bash exercises/linux/workspace.sh start
cd "$(bash exercises/linux/workspace.sh path)"
```

This makes `~/practice` with `Foo` and `Invoices` inside. Nothing else in your home directory changes. To use another place, give it as the last argument or set `PRACTICE_ROOT`:

```sh
bash exercises/linux/workspace.sh start "$HOME/my practice"
```

The script `samples/setup [ROOT]` does the same work for the root you name.

## Restore and repeat

| Command | Effect |
| --- | --- |
| `workspace.sh restore` | Rewrites `Foo` and `Invoices`. Your other files stay. |
| `workspace.sh reset` | Deletes the practice root and builds it again. |
| `workspace.sh path` | Prints the practice root. |

`reset` deletes only a root that `workspace.sh` made. It refuses any other directory, and `start` refuses a non-empty directory that is not a practice root.

## Check the setup

```sh
bash exercises/linux/test_workspace.sh
```

The test runs twice under a temporary home, in a path with spaces. It checks the files, the invoice totals (trucks 1500, combines 4400, tractors 3300) and that nothing outside the root changes.

## Disposable environment (optional)

Docker gives a clean Ubuntu userspace. The ordinary setup above works without it.

```sh
bash exercises/linux/env/docker.sh shell   # new container, fixtures ready
bash exercises/linux/env/docker.sh test    # run the check in a container
```

Exit the shell to remove the container. Run `shell` again to reset. Set `PRACTICE_IMAGE` to use another image. A lesson that needs BusyBox can use the `busybox` image the same way. Windows Sandbox can host a Windows-side walkthrough; this step does not need it.
