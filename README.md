# Asset Vantage QnA System

A Django-based QnA system for Asset Vantage investment platform with AI-powered responses and screenshot support.

## Features

- 🤖 **AI-Powered QnA**: Uses Google AI (Gemini) to generate intelligent responses
- 📄 **PDF Knowledge Base**: Upload and process PDF documents for context
- 🖼️ **Screenshot Support**: Show relevant screenshots with red highlights to guide users
- 💬 **Chat Interface**: Modern, responsive chat UI
- 🔧 **Admin Panel**: Easy management of PDFs and screenshots
- 📱 **Responsive Design**: Works on desktop and mobile devices

## How It Works

1. **Upload PDFs**: Add your financial documents to the knowledge base
2. **Upload Screenshots**: Add screenshots with descriptive names (e.g., `mf_add.jpg`, `fi_add.jpg`)
3. **Ask Questions**: Users can ask questions about mutual funds, fixed income, etc.
4. **Get Answers**: AI provides answers based on PDF content + relevant screenshots

## Screenshot Naming Convention

Use descriptive names for your screenshots:
- `mf_add.jpg` - Mutual Fund Add Screen
- `mf_delete.jpg` - Mutual Fund Delete Screen  
- `fi_add.jpg` - Fixed Income Add Screen
- `fi_edit.jpg` - Fixed Income Edit Screen
- `portfolio_view.jpg` - Portfolio View Screen

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Create a `.env` file in the root directory:

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
GOOGLE_AI_API_KEY=your-google-ai-api-key
GOOGLE_AI_MODEL=gemini-1.5-flash
```

### 3. Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 5. Run the Server

```bash
python manage.py runserver
```

## Usage

### For Users
1. Visit `http://localhost:8000/`
2. Ask questions like:
   - "What is MF and how can I add MF transaction to system?"
   - "How do I delete a fixed income entry?"
   - "Show me how to view my portfolio"

### For Admins
1. Visit `http://localhost:8000/admin-interface/`
2. Upload PDF documents for knowledge base
3. Upload screenshots with proper naming
4. Monitor conversations and system usage

## API Endpoints

- `POST /api/ask/` - Ask a question
- `GET/POST /api/pdfs/` - Manage PDF documents
- `GET/POST /api/images/` - Manage screenshots
- `GET /api/conversations/` - Get conversation history

## Example API Usage

### Ask a Question
```bash
curl -X POST http://localhost:8000/api/ask/ \
  -H "Content-Type: application/json" \
  -d '{"question": "What is MF and how can I add MF transaction to system?"}'
```

### Upload PDF
```bash
curl -X POST http://localhost:8000/api/pdfs/ \
  -F "title=User Manual" \
  -F "file=@manual.pdf"
```

### Upload Screenshot
```bash
curl -X POST http://localhost:8000/api/images/ \
  -F "name=mf_add" \
  -F "description=Mutual Fund Add Screen" \
  -F "image=@mf_add.jpg"
```

## Project Structure

```
asset_vantage/
├── asset_vantage/          # Main Django project
│   ├── settings.py         # Django settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py            # WSGI configuration
├── qna_system/            # QnA app
│   ├── models.py          # Database models
│   ├── views.py           # API views
│   ├── services.py        # Business logic
│   ├── serializers.py     # API serializers
│   └── urls.py            # App URLs
├── templates/             # HTML templates
│   └── qna_system/
│       ├── qna_interface.html
│       └── admin_interface.html
├── media/                 # Uploaded files
├── static/                # Static files
├── requirements.txt       # Python dependencies
└── manage.py             # Django management script
```

## Customization

### Adding New Image Types
Edit `qna_system/services.py` and add new mappings:

```python
image_mappings = {
    'mf': ['mutual fund', 'mf'],
    'fi': ['fixed income', 'fi'],
    'equity': ['equity', 'stocks'],  # Add new type
    'add': ['add', 'create', 'new'],
    'delete': ['delete', 'remove'],
    # ... more mappings
}
```

### Modifying AI Prompts
Edit the system prompt in `qna_system/services.py`:

```python
system_prompt = f"""You are a helpful assistant for Asset Vantage, a financial investment platform. 
Answer questions based on the following knowledge base:

{knowledge}

When providing instructions, mention that you can show relevant screenshots to help guide the user.
Keep answers concise but informative."""
```

## Troubleshooting

### Common Issues

1. **Google AI API Error**: Check your API key in `.env` file
2. **Image Not Showing**: Ensure image names match the mapping rules
3. **PDF Processing Error**: Check if PDF is readable and not corrupted
4. **Database Errors**: Run `python manage.py migrate`

### Debug Mode
Set `DEBUG=True` in `.env` to see detailed error messages.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support, please contact the development team or create an issue in the repository.
