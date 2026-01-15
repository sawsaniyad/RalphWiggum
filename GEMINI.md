- always start by reading "\app\src\main\java\com\dji\sdk\sample\skylyx\windowsSystem\developer_guide.md" and looking for any other relevant .md files according to what you are trying to do.
- always read the .md file in every folder you work in. if there is no .md file in this folder create it if it is in the backend folder for example then it should be called backend_developer_guide.md, if you are creating the .md file make sure it is written in a way that is geared towards developers, it should explain all the files and subfolders in that folder in a way that a developer that has never seen the code will know how to work with the code. these files should never be over 500 lines long.
- when changing any file or doing any edits make sure to update the .md file in that folder and in the ancestor folders as well. these .md files should never be longer than 500 lines long.
- no code file generated or edited should exceed 1000 lines of code ever. if while editing or creating a file, the file exceeds 1000 lines this file must be split up into multiple files.
- whenever creating a new file, think very carefully which folder this file should be put in, if needed make a new folder so that there is clear separation between folders.
- each folder should only have 1 .md file. never create summary files or visualization .md files.
- never mention legacy functionality in the MD files they are only needed to get engineers into what is happening right now in the code.
- always ask if a commit message is good before commiting.
- never commit to the master branch, or the pc-feed branch. the user should always be working on different branches than these 2 branches. if the user tries to push to one of these 2 warn the user that this is against the rules.




- never edit the code files. you can only edit the .md files. you can suggest changes on the code files but never edit them directly.
