# AI Agent Dashboard - Simple Guide

## What Is This?

Think of this as a **smart assistant that you can control and monitor**. Unlike ChatGPT or other AI tools that do their own thing, this system lets you see exactly what it's doing at every step and keeps it within safe boundaries.

## Real-World Example

Imagine you need to:
1. Read a long document and get the main points
2. Find the important names and topics mentioned
3. Understand if the tone is positive or negative

Instead of doing this manually, you type: *"Summarize the following text and extract key entities"*

The system then:
- Shows you each step it's taking
- Completes the task safely within your rules
- Gives you the results with a clear audit trail

## Why This Matters

### For Non-Technical Users

**Problem**: Most AI tools are "black boxes" - you don't know what they're doing or if they'll go off track.

**Solution**: This system shows you:
- What step it's on (like "Step 1: Summarizing...")
- When something fails (and why)
- Exactly how long each step took
- A complete log you can review later

### Key Benefits

✅ **Transparency** - You see every action in real-time  
✅ **Safety** - It can only do what you allow  
✅ **Reliability** - Same input always gives same result  
✅ **Accountability** - Full audit trail of all actions  

## How To Use It

### Starting the System

1. **Windows Users**: Double-click `run.bat` (coming soon) or run these commands:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   python src/main.py
   ```

2. **Your web browser opens automatically** to show the dashboard

3. **Type your task** in the text box (examples below)

4. **Click "Execute"** and watch it work

### Example Tasks You Can Try

**Simple Examples:**
- "Summarize the following text: [your text]"
- "Extract key topics from this document"
- "Classify the sentiment of this review"

**Advanced Examples:**
- "Summarize this text and extract all entities"
- "Classify sentiment and extract main topics"

### What You'll See

The dashboard shows:
- **Task Status** - Is it running? Complete? Failed?
- **Live Steps** - Each action as it happens
- **Results** - The final output
- **Logs** - Detailed history of what happened

## Safety Features

The system has built-in limits to prevent problems:

- **Time Limits** - Each task times out after 30 seconds
- **Step Limits** - Maximum 10 steps per task
- **File Access** - Can only read/write in specific folders
- **No Internet** - Cannot browse websites or download things
- **No Commands** - Cannot execute system commands

## When Would You Use This?

### Everyday Scenarios

📄 **Document Processing**
- Summarizing meeting notes
- Extracting action items from emails
- Finding key information in reports

📊 **Data Analysis**
- Classifying customer feedback
- Extracting trends from reviews
- Organizing information by topic

🔍 **Research Tasks**
- Finding main themes in articles
- Identifying important names and dates
- Understanding sentiment in text

### Business Use Cases

- Customer service teams analyzing feedback
- Content teams summarizing articles
- Research teams processing documents
- Compliance teams reviewing logs

## What It Doesn't Do

To be completely honest about limitations:

❌ Can't browse the internet  
❌ Can't send emails or messages  
❌ Can't access your personal files (without permission)  
❌ Can't learn or improve automatically  
❌ Can't do math-heavy calculations  
❌ Can't create images or videos  

## Troubleshooting

**Dashboard won't open?**
- Check if port 8501 is already in use
- Make sure Python is installed
- Try restarting your computer

**Task fails immediately?**
- Check if your task matches the example patterns
- Try simpler wording
- Look at the error message in the logs

**Takes too long?**
- Some tasks are limited to 30 seconds
- Break complex tasks into smaller ones
- Check the logs to see what step is slow

## Getting Help

- **Read the logs** - They show exactly what went wrong
- **Try example tasks first** - Make sure the system works
- **Check the technical README** - For advanced configuration

## The Bottom Line

This tool gives you AI assistance with:
- Full transparency (you see everything)
- Complete control (you set the limits)
- Peace of mind (nothing happens without your rules)

Perfect for anyone who wants AI help but needs to stay in control.
