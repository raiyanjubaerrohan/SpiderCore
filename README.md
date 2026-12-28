# SpiderCore
The real project of the compiler front-end.

## Overview
I started it for fun but I am now serious and I want to make a real one.
So, I am retrying this time. I am rewritting the parser and symantics analyzer
and trying to put a common sence in this.

## the job
it's job is simple. Take the language file, parse, analyze then output
LLVM IR. I was gettting frustrated by C because while writting my OS kernel
I had to always put brakets around `if` and `while` conditions,
this was so much to do and there is a confusing syntax of pointers and dereference.
some of the symbols don't make sence at all. so, I decide make it lighter but keep
core. So, spider's concept was born in my head, "A simple language that
don't have that much boiler plate code but actually C under it".

it don't intent to replace C itself, C has been the goat. It just removes the
extra syntax code and makes it readable and writable in short words.

## installation
this has one dependency: llvmlite
I promise that I will soon remove this dependency.
I hate dependencies, they annoy me all the time.
everything to be light and fast.

**pip** might your preferred tool for it.
as long I know it is also available in **conda**

let's begin:

### windows
for windows you can use both *pip* and *conda*
choise is yours

```cmd
pip install llvmlite
```

### linux and macOS
since linux and macOS shares the same shell both can run it.
```bash
pip install llvmlite
```
<br/>
<br/>

**pip** is techincally universal. so one command to rule them all.


## How to run?
once everything is setted up we can run it right away.
the main command is:
```bash
python main.py example.sp
```

or running
```bash
python main.py -h
```
shows you the help.


## Contributions
Usally I code solo. At this time, I heve zero friends who can help me.
I would love to get help from you. and thank you for reading to this far.
I have described the rules of how to code in this repo in `docs/contract_code.md`.
Thanks you for visiting my repo, and if you find any issue please report me.
Thanks once again if you can help me with any issue.


