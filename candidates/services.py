from django.http import FileResponse, Http404


def resume_response(profile):

    if not profile.resume:
        raise Http404('Resume not found.')

    try:
        resume_file = profile.resume.open('rb')

    except FileNotFoundError:
        raise Http404('Resume file not found.')

    response = FileResponse(
        resume_file,
        as_attachment=True,
        filename='resume.pdf',
        content_type='application/pdf'
    )

    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'

    return response