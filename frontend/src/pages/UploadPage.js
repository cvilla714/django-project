import React, { useRef, useState } from 'react';
import { gql, useApolloClient, useMutation, useQuery } from '@apollo/client';
import { Navigate, useNavigate } from 'react-router-dom';
import { errorMessage } from '../auth';
import './UploadPage.css'; // Import the CSS for styling

const MAX_IMAGE_MB = 3;

const MY_IMAGES = gql`
  query MyImages {
    myImages {
      id
      imageUrl
    }
  }
`;

const UPLOAD_IMAGE = gql`
  mutation UploadImage($image: String!) {
    uploadImage(image: $image) {
      success
    }
  }
`;

const UploadPage = () => {
  const fileInput = useRef(null);
  const [image, setImage] = useState(null); // The chosen image as a data URL
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const client = useApolloClient();
  const navigate = useNavigate();
  const signedIn = Boolean(localStorage.getItem('token'));

  const { data, error: imagesError } = useQuery(MY_IMAGES, {
    skip: !signedIn,
    fetchPolicy: 'cache-and-network', // Image links expire, so ask for new ones
  });
  const [uploadImage, { loading }] = useMutation(UPLOAD_IMAGE, {
    refetchQueries: [MY_IMAGES],
  });

  const handleSignOut = () => {
    localStorage.removeItem('token');
    client.clearStore();
    navigate('/');
  };

  const handleImageChange = (event) => {
    const file = event.target.files[0];
    setImage(null);
    setMessage('');
    setError('');
    if (!file) return;
    if (file.size > MAX_IMAGE_MB * 1024 * 1024) {
      setError(`Please choose an image smaller than ${MAX_IMAGE_MB} MB.`);
      return;
    }

    const reader = new FileReader();
    reader.onload = () => setImage(reader.result);
    reader.readAsDataURL(file);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      await uploadImage({ variables: { image: image.split(',')[1] } });
      setMessage('Image uploaded successfully!');
      setImage(null);
      fileInput.current.value = '';
    } catch (err) {
      setError(errorMessage(err));
    }
  };

  if (!signedIn) return <Navigate to="/" replace />;

  const images = data?.myImages || [];

  return (
    <div className="upload-page">
      <div className="upload-container">
        <h2>Upload an Image</h2>
        <form onSubmit={handleSubmit}>
          <input
            ref={fileInput}
            type="file"
            aria-label="Image"
            accept="image/jpeg,image/png,image/gif,image/webp"
            onChange={handleImageChange}
          />
          <p className="upload-hint">JPEG, PNG, GIF or WebP, up to {MAX_IMAGE_MB} MB.</p>

          {/* Image preview section */}
          {image && (
            <div className="image-preview-container">
              <img src={image} alt="Preview" className="image-preview" />
            </div>
          )}

          {error && <p className="form-error" role="alert">{error}</p>}
          {message && <p className="uploaded-message" role="status">{message}</p>}

          <button type="submit" className="upload-button" disabled={!image || loading}>
            {loading ? 'Uploading...' : 'Upload Image'}
          </button>
        </form>

        <h3>Your images</h3>
        {imagesError ? (
          <p className="form-error" role="alert">
            Your images could not be loaded. Please sign out and log in again.
          </p>
        ) : images.length ? (
          <div className="gallery">
            {images.map(({ id, imageUrl }) => (
              <a key={id} href={imageUrl} target="_blank" rel="noopener noreferrer">
                <img src={imageUrl} alt={`Upload ${id}`} />
              </a>
            ))}
          </div>
        ) : (
          <p className="upload-hint">You have not uploaded any images yet.</p>
        )}

        <button type="button" className="sign-out-button" onClick={handleSignOut}>
          Sign Out
        </button>
      </div>
    </div>
  );
};

export default UploadPage;
