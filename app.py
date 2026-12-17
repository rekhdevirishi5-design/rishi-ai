except requests.HTTPError as e:
    status = e.response.status_code
    detail = e.response.text[:1000]

    raise HTTPException(
        status_code=502,
        detail=f"Gemini API error ({status}): {detail}"
    )

except requests.RequestException as e:
    raise HTTPException(
        status_code=502,
        detail=f"Connection error: {type(e).__name__}"
    )